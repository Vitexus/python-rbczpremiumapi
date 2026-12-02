# GetBalance400Response


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**error** | **str** | Invalid date. Parameter &#x60;date&#x60; must not be older than 90 days and must not be dated in the future. | [optional] 
**error_description** | **str** |  | [optional] 

## Example

```python
from rbczpremiumapi.Model.get_balance400_response import GetBalance400Response

# TODO update the JSON string below
json = "{}"
# create an instance of GetBalance400Response from a JSON string
get_balance400_response_instance = GetBalance400Response.from_json(json)
# print the JSON string representation of the object
print(GetBalance400Response.to_json())

# convert the object into a dict
get_balance400_response_dict = get_balance400_response_instance.to_dict()
# create an instance of GetBalance400Response from a dict
get_balance400_response_from_dict = GetBalance400Response.from_dict(get_balance400_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


