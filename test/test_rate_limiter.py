# coding: utf-8

"""Tests for RateLimiter."""

import time
from unittest.mock import MagicMock

import pytest

from rbczpremiumapi.RateLimit.rate_limiter import RateLimiter
from rbczpremiumapi.RateLimit.rate_limit_exceeded_exception import RateLimitExceededException
from rbczpremiumapi.RateLimit.rate_limit_store_interface import RateLimitStoreInterface


def _make_store() -> MagicMock:
    return MagicMock(spec=RateLimitStoreInterface)


class TestRateLimiter:
    def test_is_wait_mode_default_true(self):
        limiter = RateLimiter(_make_store())
        assert limiter.is_wait_mode() is True

    def test_is_wait_mode_false(self):
        limiter = RateLimiter(_make_store(), wait_mode=False)
        assert limiter.is_wait_mode() is False

    def test_handle_rate_limits_calls_store_set(self):
        store = _make_store()
        limiter = RateLimiter(store)
        now = int(time.time())
        limiter.handle_rate_limits("client", 1, 2, now)
        assert store.set.call_count == 2
        store.set.assert_any_call("client", "second", 1, now)
        store.set.assert_any_call("client", "day", 2, now)

    def test_check_before_request_does_not_throw(self):
        store = _make_store()
        store.get.return_value = {"remaining": 1, "timestamp": int(time.time())}
        limiter = RateLimiter(store)
        limiter.check_before_request("client")  # should not raise

    def test_check_before_request_raises_when_day_exceeded_no_wait(self):
        store = _make_store()
        store.get.side_effect = lambda cid, window: {
            "second": {"remaining": 5, "timestamp": int(time.time())},
            "day": {"remaining": 0, "timestamp": int(time.time())},
        }[window]
        limiter = RateLimiter(store, wait_mode=False)
        with pytest.raises(RateLimitExceededException):
            limiter.check_before_request("client")


class TestPaceOperation:
    def test_spaces_calls_of_limited_operation(self, tmp_path):
        limiter = RateLimiter(_make_store(), lock_dir=str(tmp_path))
        start = time.monotonic()
        for _ in range(3):
            limiter.pace_operation("cert", "getTransactionList", 4)
        # three calls at 4/s need at least two 0.25 s gaps
        assert time.monotonic() - start >= 0.45
        assert (tmp_path / "rbczpremiumapi_cert_getTransactionList.last").exists()

    def test_zero_limit_disables_pacing(self, tmp_path):
        limiter = RateLimiter(_make_store(), lock_dir=str(tmp_path))
        start = time.monotonic()
        for _ in range(5):
            limiter.pace_operation("cert", "getTransactionList", 0)
        assert time.monotonic() - start < 0.1
        assert not list(tmp_path.iterdir())

    def test_limited_operation_of_recognises_transaction_list(self):
        assert RateLimiter.limited_operation_of(
            "GET", "/rbcz/premium/api/accounts/123/CZK/transactions"
        ) == "getTransactionList"
        assert RateLimiter.limited_operation_of(
            "GET", "/rbcz/premium/mock/accounts/123/CZK/transactions"
        ) == "getTransactionList"
        assert RateLimiter.limited_operation_of("GET", "/rbcz/premium/api/accounts") is None
        assert RateLimiter.limited_operation_of(
            "POST", "/rbcz/premium/api/accounts/123/CZK/transactions"
        ) is None
        assert RateLimiter.OPERATION_LIMITS_PER_SECOND["getTransactionList"] == 4

    def test_future_or_garbage_stamp_cannot_stall(self, tmp_path):
        limiter = RateLimiter(_make_store(), lock_dir=str(tmp_path))
        stamp = tmp_path / "rbczpremiumapi_cert_getTransactionList.last"
        for planted in (f"{time.time() + 3600:.6f}", "inf", "nan", "garbage"):
            stamp.write_text(planted)
            start = time.monotonic()
            limiter.pace_operation("cert", "getTransactionList", 4)
            assert time.monotonic() - start <= 0.3

    def test_symlinked_stamp_is_not_followed(self, tmp_path):
        target = tmp_path / "victim"
        target.write_text("keep")
        (tmp_path / "rbczpremiumapi_cert_getTransactionList.last").symlink_to(target)
        RateLimiter(_make_store(), lock_dir=str(tmp_path)).pace_operation("cert", "getTransactionList", 4)
        assert target.read_text() == "keep"

    def test_fifo_stamp_cannot_block(self, tmp_path):
        import os
        os.mkfifo(tmp_path / "rbczpremiumapi_cert_getTransactionList.last")
        start = time.monotonic()
        RateLimiter(_make_store(), lock_dir=str(tmp_path)).pace_operation("cert", "getTransactionList", 4)
        assert time.monotonic() - start <= 0.3
