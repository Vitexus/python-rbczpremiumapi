# coding: utf-8

"""
Rate limiter that enforces per-second and per-day request limits.

The logic mirrors the PHP ``RateLimiter`` class so that both PHP and Python
applications sharing the same ``RateLimitStoreInterface`` backend will
cooperatively respect the API rate limits.
"""

import logging
import math
import os
import re
import stat
import tempfile
import time
from typing import Optional

from rbczpremiumapi.RateLimit.rate_limit_exceeded_exception import RateLimitExceededException
from rbczpremiumapi.RateLimit.rate_limit_store_interface import RateLimitStoreInterface

logger = logging.getLogger(__name__)


class RateLimiter:
    """Enforces per-client rate limits using a pluggable storage backend.

    :param store: storage backend for per-client rate-limit state
    :param wait_mode: if ``True`` the limiter sleeps until the window resets;
        if ``False`` it raises :class:`RateLimitExceededException`
    """

    #: Operations with a lower per-second limit than the default 10 req/s
    #: (same table as the PHP ``ApiClient::OPERATION_LIMITS_PER_SECOND``).
    OPERATION_LIMITS_PER_SECOND = {
        "getTransactionList": 4,
    }

    _TRANSACTIONS_PATH = re.compile(r"/rbcz/premium/(api|mock)/accounts/[^/]+/[^/]+/transactions$")

    def __init__(
        self,
        store: RateLimitStoreInterface,
        wait_mode: bool = True,
        lock_dir: Optional[str] = None,
    ) -> None:
        self._store = store
        self._wait_mode = wait_mode
        self._lock_dir = lock_dir or tempfile.gettempdir()

    @classmethod
    def limited_operation_of(cls, method: str, path: str) -> Optional[str]:
        """Return the operation name when the request falls under a lower
        per-second limit (see :attr:`OPERATION_LIMITS_PER_SECOND`), else ``None``.

        :param method: HTTP method of the request
        :param path: URL path of the request
        """
        if method.upper() == "GET" and cls._TRANSACTIONS_PATH.search(path):
            return "getTransactionList"
        return None

    def pace_operation(self, client_id: str, operation: str, per_second: int) -> None:
        """Space calls of one operation so they stay under *per_second*.

        The time of the last call is kept in
        ``<lock_dir>/rbczpremiumapi_<client>_<operation>.last`` - the same file
        the PHP library uses, so PHP and Python processes on one host pace
        each other. In a shared directory the stamp is untrusted: the wait is
        capped at one interval and symlinks are not followed. Pass a private
        ``lock_dir`` (e.g. under ``/var/lib/<app>``) in production.

        :param client_id: identifier of the client (certificate fingerprint)
        :param operation: operation name, e.g. ``getTransactionList``
        :param per_second: allowed calls per second; ``0`` disables pacing
        """
        if per_second <= 0:
            return

        interval = 1.0 / per_second
        safe_id = re.sub(r"[^a-zA-Z0-9_.-]", "_", f"{client_id}_{operation}")
        stamp_file = os.path.join(self._lock_dir, f"rbczpremiumapi_{safe_id}.last")

        last = 0.0
        try:
            fd = self._open_stamp(stamp_file, os.O_RDONLY)
            with os.fdopen(fd, "r", encoding="ascii") as handle:
                last = float(handle.read(32).strip() or 0)
        except (OSError, ValueError):
            last = 0.0

        now = time.time()
        # The stamp file may live in a shared directory: never trust it to
        # make us wait longer than one interval.
        if not math.isfinite(last) or last > now:
            last = 0.0
        wait = min(max(last + interval - now, 0.0), interval)
        if wait > 0:
            time.sleep(wait)

        try:
            fd = self._open_stamp(stamp_file, os.O_WRONLY | os.O_CREAT)
            with os.fdopen(fd, "w", encoding="ascii") as handle:
                handle.truncate(0)
                handle.write(f"{time.time():.6f}")
        except OSError as error:
            logger.debug("Cannot record pacing stamp %s: %s", stamp_file, error)

    def is_wait_mode(self) -> bool:
        """Return ``True`` if the limiter is configured to wait on exhaustion."""
        return self._wait_mode

    def handle_rate_limits(
        self,
        client_id: str,
        remaining_second: int,
        remaining_day: int,
        timestamp: int,
    ) -> None:
        """Store remaining rate-limit counts for both windows.

        :param client_id: fingerprint identifying the client
            (e.g. certificate SHA-1, serial + issuer)
        :param remaining_second: remaining requests in the 1-second window
        :param remaining_day: remaining requests in the 24-hour window
        :param timestamp: UNIX timestamp when the limits were observed
        """
        self._store.set(client_id, "second", remaining_second, timestamp)
        self._store.set(client_id, "day", remaining_day, timestamp)

    def check_before_request(self, client_id: str) -> None:
        """Ensure the client is allowed to make the next request.

        For the **second** window the limiter always waits (it is at most 1 s).
        For the **day** window behaviour depends on *wait_mode*: sleep or raise.

        :param client_id: identifier of the client whose limits are checked
        :raises RateLimitExceededException: if a day limit is exceeded and
            wait mode is disabled
        """
        now = int(time.time())

        second = self._store.get(client_id, "second")
        day = self._store.get(client_id, "day")

        # second window
        if second and second["remaining"] <= 0:
            wait = max(0, 1 - (now - second["timestamp"]))
            if wait > 0:
                logger.warning(
                    "Rate-limit (second window) exceeded. Waiting %d seconds", wait
                )
                time.sleep(wait)

        # day window
        if day and day["remaining"] <= 0:
            wait = max(0, 86400 - (now - day["timestamp"]))
            if wait > 0:
                if self._wait_mode:
                    logger.warning(
                        "Rate-limit (day window) exceeded. Waiting %d seconds", wait
                    )
                    time.sleep(wait)
                else:
                    raise RateLimitExceededException(
                        "Rate-limit (day window) exceeded"
                    )

    @staticmethod
    def _open_stamp(path: str, flags: int) -> int:
        """Open a pacing stamp without trusting the (possibly shared) directory.

        Symlinks are not followed, a FIFO cannot block the open, and only a
        regular file owned by the current user is accepted.

        :raises OSError: when the path is not a usable stamp file
        """
        flags |= getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
        fd = os.open(path, flags, 0o600)
        try:
            info = os.fstat(fd)
            if not stat.S_ISREG(info.st_mode):
                raise OSError(f"{path} is not a regular file")
            if hasattr(os, "getuid") and info.st_uid != os.getuid():
                raise OSError(f"{path} is owned by another user")
        except OSError:
            os.close(fd)
            raise
        return fd
