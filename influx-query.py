import os, time
from influxdb_client_3 import InfluxDBClient3, Point
from influxdb_client.client.write_api import SYNCHRONOUS

import os
from datetime import datetime

token = os.environ.get("INFLUXDB_TOKEN")
org = os.environ.get("INFLUXDB_ORG")
host = os.environ.get("INFLUXDB_HOST")

client = InfluxDBClient3(host=host, token=token, org=org)

database="nmea-pgn"

query = """SELECT *
FROM 'nmea-all-pgn'
WHERE time >= now() - interval '24 hours'
AND ('COG' IS NOT NULL OR 'SOG' IS NOT NULL)"""

# Execute the query
table = client.query(query=query, database="nmea-all-pgn", language='sql')

# Convert to dataframe
df = table.to_pandas().sort_values(by="time")
print(df)