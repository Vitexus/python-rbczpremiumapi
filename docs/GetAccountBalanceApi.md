# rbczpremiumapi.GetAccountBalanceApi

All URIs are relative to *https://api.rb.cz*

Method | HTTP request | Description
------------- | ------------- | -------------
[**get_balance**](GetAccountBalanceApi.md#get_balance) | **GET** /rbcz/premium/api/accounts/{accountNumber}/balance | 


# **get_balance**
> GetBalance200Response get_balance(x_ibm_client_id, x_request_id, account_number, psu_ip_address=psu_ip_address, var_date=var_date)

Get balance for given accounts. In addition, balances must not be older than 90 days and must not be dated in the future – see request parameter `date`.

Balance can be of one of the following types in this table:

| Abbreviation  | Balance type      | Description                                                                                        | 
| ------------- | ----------------- | -------------------------------------------------------------------------------------------------- |
| CLAV          | Available balance | Available balance on the account in the time of the response to the request with credit limit      |
| CLBD          | Booking balance   | Actual accounting balance on the account                                                           |
| CLAB          | Actual balance    | Available balance on the account in the time of the response to the request without credit limit   |
| BLCK          | Blocked balance   | Sum of blocked amounts on the account                                                              |


### Example


```python
import rbczpremiumapi
from rbczpremiumapi.models.get_balance200_response import GetBalance200Response
from rbczpremiumapi.rest import ApiException
from pprint import pprint

# Defining the host is optional and defaults to https://api.rb.cz
# See configuration.py for a list of all supported configuration parameters.
configuration = rbczpremiumapi.Configuration(
    host = "https://api.rb.cz"
)


# Enter a context with an instance of the API client
with rbczpremiumapi.ApiClient(configuration) as api_client:
    # Create an instance of the API class
    api_instance = rbczpremiumapi.GetAccountBalanceApi(api_client)
    x_ibm_client_id = 'x_ibm_client_id_example' # str | ClientID obtained from Developer Portal - when you registered your app with us.
    x_request_id = 'x_request_id_example' # str | Unique request id provided by consumer application for reference and auditing.
    account_number = 'account_number_example' # str | The number of account without prefix and bankCode
    psu_ip_address = 'psu_ip_address_example' # str | IP address of a client - the end IP address of the client application (no server) in IPv4 or IPv6 format. If the bank client (your user) uses a browser by which he accesses your server app, we need to know the IP address of his browser. Always provide the closest IP address to the real end-user possible. (optional)
    var_date = '2013-10-20' # date | Defines date until which balance transactions will be requested. Example values - 2026-08-20 (optional)

    try:
        api_response = api_instance.get_balance(x_ibm_client_id, x_request_id, account_number, psu_ip_address=psu_ip_address, var_date=var_date)
        print("The response of GetAccountBalanceApi->get_balance:\n")
        pprint(api_response)
    except Exception as e:
        print("Exception when calling GetAccountBalanceApi->get_balance: %s\n" % e)
```



### Parameters


Name | Type | Description  | Notes
------------- | ------------- | ------------- | -------------
 **x_ibm_client_id** | **str**| ClientID obtained from Developer Portal - when you registered your app with us. | 
 **x_request_id** | **str**| Unique request id provided by consumer application for reference and auditing. | 
 **account_number** | **str**| The number of account without prefix and bankCode | 
 **psu_ip_address** | **str**| IP address of a client - the end IP address of the client application (no server) in IPv4 or IPv6 format. If the bank client (your user) uses a browser by which he accesses your server app, we need to know the IP address of his browser. Always provide the closest IP address to the real end-user possible. | [optional] 
 **var_date** | **date**| Defines date until which balance transactions will be requested. Example values - 2026-08-20 | [optional] 

### Return type

[**GetBalance200Response**](GetBalance200Response.md)

### Authorization

No authorization required

### HTTP request headers

 - **Content-Type**: Not defined
 - **Accept**: application/json

### HTTP response details

| Status code | Description | Response headers |
|-------------|-------------|------------------|
**200** | Account with currencyFolders and balances. |  -  |
**400** | Bad request, validation error. |  -  |
**401** | Client certificate serial number is missing, or the certificate is in an invalid state (blocked, terminated, or otherwise not accepted for mTLS). Observed production body: &#x60;{\&quot;error\&quot;:\&quot;UNAUTHORISED\&quot;,\&quot;error_description\&quot;:\&quot;Certificate is terminated\&quot;}&#x60;. Other observed &#x60;error_description&#x60; for the same &#x60;error&#x60;: &#x60;Certificate is blocked&#x60;.  |  -  |
**403** | Certficate is valid but user has no sufficient rights to access resource. |  -  |
**404** | Indicates that requested resource does not exist. |  -  |
**429** | User has sent too many requests in a given amount of time. |  -  |

[[Back to top]](#) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to Model list]](../README.md#documentation-for-models) [[Back to README]](../README.md)

