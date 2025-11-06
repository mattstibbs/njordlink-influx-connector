import asyncio
# NOTE: MQL queries must be passed as a Uint8Array (BSON-encoded).
# You'll need to use a BSON library (e.g., pip install pymongo) to encode your query stages.
import bson
import os
from viam.rpc.dial import DialOptions, Credentials
from viam.app.viam_client import ViamClient

ORG_ID = os.environ.get("VIAM_ORG_ID")

async def connect() -> ViamClient:
    API_KEY_ID = os.environ.get("VIAM_API_KEY_ID")
    API_KEY = os.environ.get("VIAM_API_KEY")

    dial_options = DialOptions(
      credentials=Credentials(
        type="api-key",
        payload=API_KEY,
      ),
      auth_entity=API_KEY_ID
    )

    return await ViamClient.create_from_dial_options(dial_options)

async def main(time_from, 
               time_to):
    viam_client = await connect()
    data_client = viam_client.data_client
    organization_id = ORG_ID

    raw_mql_stages_filtered_by_pgns = [
        {
            "$match": {
                "time_received": {
                "$gte": time_from,
                "$lte": time_to
                },
                "component_name": "sensor-json"
            }
        },
        {
            "$addFields": {
            "data.readings.data": {
                "$filter": {
                "input": "$data.readings.data",
                "as": "r",
                "cond": {
                    "$in": [
                    { "$ifNull": [ "$$r.pgn", -1 ] },
                    [ 129025 ]
                    ]
                }
                }
            }
            }
        },
        {
            "$match": {
            "data.readings.data.0": { "$exists": True }
            }
        },
        {
            "$sort": {
            "time_received": 1
            }
        }
    ]

    tabular_data_source_type = "TABULAR_DATA_SOURCE_TYPE_STANDARD"

    serialized_mql_stages = [bson.encode(stage) for stage in raw_mql_stages_filtered_by_pgns]
    
    my_data = await data_client.tabular_data_by_mql(
        organization_id=organization_id,
        mql_binary=serialized_mql_stages,
        tabular_data_source_type=tabular_data_source_type
    )
    
    # print(my_data)

    list_of_pgn_entries = []

    for result in my_data:
        for sentence_dict in result['data']['readings']['data']:
            sentence_dict['robot_id'] = result['robot_id']
            sentence_dict['timestamp'] = result['time_received']
            if 'latitude' in sentence_dict['fields']:
                sentence_dict['Latitude'] = sentence_dict['fields']['latitude']
            if 'longitude' in sentence_dict['fields']: 
                sentence_dict['Longitude'] = sentence_dict['fields']['longitude'] 
            if 'cog' in sentence_dict['fields']:
                sentence_dict['COG'] = sentence_dict['fields']['cog']
            if 'sog' in sentence_dict['fields']: 
                sentence_dict['SOG'] = sentence_dict['fields']['sog'] 
            del sentence_dict['fields']
            
            # print(sentence_dict)
            list_of_pgn_entries.append(sentence_dict)

    viam_client.close()

    print(f"{len(list_of_pgn_entries)} results returned from Viam query")
    return list_of_pgn_entries

if __name__ == '__main__':
    asyncio.run(main())