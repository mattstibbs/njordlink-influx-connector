import asyncio
import os
from datetime import datetime, timedelta

import viam_client
from influx_helpers import sanitise_field_keys
from influxdb_client_3 import (
    InfluxDBClient3,
    Point,
    WriteOptions,
    write_client_options,
)

from pgn_models import (
    pgn_127488_Engine_Parameters_Rapid, 
    pgn_127489_Engine_Parameters_Dynamic,
    pgn_127505_Fluid_Level, 
    pgn_127508_Battery_Status,
    pgn_129025_Position_Rapid,
    pgn_129026_COG_SOG_Rapid,
    pgn_127506_DC_Detailed_Status,
    pgn_128267_Depth,
    pgn_127497_Trip_Parameters_Engine
    )

token = os.environ.get("INFLUXDB_TOKEN")
org = os.environ.get("INFLUXDB_ORG")
host = os.environ.get("INFLUXDB_HOST")

write_opts = WriteOptions(
    batch_size=1_000,        # how many lines before flushing
    flush_interval=1_000,   # ms; in case you don't hit 5k quickly
    jitter_interval=200,
    retry_interval=30_000,
    max_retries=5,
    max_retry_delay=30_000,
)

write_client = InfluxDBClient3(
    host=host, 
    token=token, 
    org=org,
    write_client_options=write_client_options(
        write_options=write_opts)
)

database="nmea-all-pgn"

start_time = datetime.fromisoformat("2025-10-15T14:00:00+00:00")
end_time = datetime.fromisoformat("2025-11-01T00:00:00+00:00")

while start_time < end_time:

    time_slot_start = start_time
    time_slot_end = start_time + timedelta(minutes=30)
    print(f"Getting data between {time_slot_start} and {time_slot_end}")

    results = asyncio.run(viam_client.main(time_slot_start,time_slot_end))

    print(f"{len(results)} results for this time period")

    for result in results:

        pgn = int(result['pgn'])
        
        if pgn == 0:
            continue
        
        elif pgn == 127488:
            data = pgn_127488_Engine_Parameters_Rapid.parse_pgn_127488(result)
        
        elif pgn == 127497:
            data = pgn_127497_Trip_Parameters_Engine.parse_viam_result(result)

        elif pgn == 127489:
            data = pgn_127489_Engine_Parameters_Dynamic.parse_pgn_127489(result)
        
        elif pgn == 127505:
            data = pgn_127505_Fluid_Level.parse_pgn_127505(result)

        elif pgn == 127506:
            data = pgn_127506_DC_Detailed_Status.parse_viam_result(result)

        elif pgn == 127508:
            data = pgn_127508_Battery_Status.parse_pgn_127508(result)

        elif pgn == 128267:
            data = pgn_128267_Depth.parse_viam_result(result)

        elif pgn == 129025:
            data = pgn_129025_Position_Rapid.parse_viam_result(result)

        elif pgn == 129026:
            data = pgn_129026_COG_SOG_Rapid.parse_viam_result(result)

        else:
            continue

        point = Point.from_dict(
            data,
            write_precision='s',
            record_tag_keys=["pgn", "src", "instance", "robot_id"],
            record_time_key="timestamp"
        )

        write_client.write(database="nmea-all-pgn", record=point)

    start_time = start_time + timedelta(minutes=30)

    print(f"Start Time updated to: {start_time}")

print("Finished syncing data")
