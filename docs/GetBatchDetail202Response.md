# GetBatchDetail202Response


## Properties

Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**batch_name** | **str** | Batch name | 
**batch_file_status** | **str** | Status of batch file import | 
**create_date** | **date** | The date when the batch was created | [optional] 
**combined** | **bool** | Combined payments | [optional] 
**batch_items** | **List[object]** | Always null while the batch file is being processed. | [optional] 

## Example

```python
from rbczpremiumapi.Model.get_batch_detail202_response import GetBatchDetail202Response

# TODO update the JSON string below
json = "{}"
# create an instance of GetBatchDetail202Response from a JSON string
get_batch_detail202_response_instance = GetBatchDetail202Response.from_json(json)
# print the JSON string representation of the object
print(GetBatchDetail202Response.to_json())

# convert the object into a dict
get_batch_detail202_response_dict = get_batch_detail202_response_instance.to_dict()
# create an instance of GetBatchDetail202Response from a dict
get_batch_detail202_response_from_dict = GetBatchDetail202Response.from_dict(get_batch_detail202_response_dict)
```
[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


