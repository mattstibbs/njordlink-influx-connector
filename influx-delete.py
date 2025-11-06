import os
import requests
TOKEN = os.environ.get("INFLUXDB_TOKEN")
HOST = os.environ.get("INFLUXDB_HOST")
DB = "nmea-all-pgn"
MEASUREMENT = "Engine_Parameters_Dynamic_127488"  # this is the “table”

url = f"{HOST}/api/v3/configure/table"
params = {
    "db": DB,
    "table": MEASUREMENT,
    # optional: "hard_delete_at": "2025-12-31T23:59:59Z"
}
headers = {
    "Authorization": f"Bearer {TOKEN}",
}

resp = requests.delete(url, params=params, headers=headers)
resp.raise_for_status()
print("measurement deleted")