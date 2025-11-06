import asyncio
import os
# NOTE: MQL queries must be passed as a Uint8Array (BSON-encoded).
# You'll need to use a BSON library (e.g., pip install pymongo) to encode your query stages.
import bson
import datetime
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

async def main(time_from=datetime.datetime.fromisoformat("2025-10-18T06:00:00+00:00"), 
               time_to=datetime.datetime.fromisoformat("2025-10-18T06:30:00+00:00")):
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
                "component_name": "all-pgn"
            }
        },
        {
            "$addFields": {
            "data.readings": {
                "$arrayToObject": {
                "$filter": {
                    "input": { "$objectToArray": "$data.readings" },
                    "as": "r",
                    "cond": {
                    "$in": [
                        { "$ifNull": [ "$$r.v.pgn", -1 ] },
                        [ 129025 ]
                    ]
                    }
                }
                }
            }
            }
        },
        {
            "$match": {
            "data.readings": { "$ne": {} }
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
        for pgn, fields in result['data']['readings'].items():
            fields['robot_id'] = result['robot_id']
            # print(fields)
            list_of_pgn_entries.append(fields)

    viam_client.close()

    print(f"{len(list_of_pgn_entries)} results returned from Viam query")
    return list_of_pgn_entries

if __name__ == '__main__':
    asyncio.run(main())