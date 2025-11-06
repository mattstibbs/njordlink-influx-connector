# pip install viam-sdk
import asyncio
import gzip
import json
import os
import bson
from dotenv import load_dotenv
import time
from pathlib import Path
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Optional
from decimal import Decimal

from viam.rpc.dial import DialOptions, Credentials
from viam.app.viam_client import ViamClient

# Load environment variables from .env file
load_dotenv()

# Access variables using os.getenv()
API_KEY_ID = os.environ.get("VIAM_API_KEY_ID")
API_KEY = os.environ.get("VIAM_API_KEY")


# ============================
# CONFIG
# ============================
# API_KEY_ID = "b7b73d9b-c69d-45ec-8ca6-a7201f0bcd62" # Replace "<API-KEY-ID>" with an API key ID
# API_KEY = "cs2h2cb4rpbcoi4m2ven1l1f0nisw0yj" # Replace "<API-KEY>" with an API key

print(API_KEY_ID)
print(API_KEY)

ORG_ID = os.environ.get("VIAM_ORG_ID")
LOCATION_ID = os.environ.get("VIAM_LOCATION_ID")
COMPONENT_NAME = "all-pgn"           # your NjordLink+ rollup
COMPONENT_API = "rdk:component:sensor"

# Date window (UTC)
START = datetime(2025, 10, 24, tzinfo=timezone.utc)
END   = datetime(2025, 11, 3, tzinfo=timezone.utc)

PAGE_SIZE = 100
SLEEP_BETWEEN_PAGES_SEC = 0.2
BACKUP_ROOT = Path(f"viam-backup-{COMPONENT_NAME}")

def _default_iso(o):
    # serialize datetimes losslessly as ISO 8601 strings
    if isinstance(o, datetime):
        # keep whatever timezone info exists; if none, don’t invent one
        return o.isoformat()
    if isinstance(o, Decimal):
        return float(o)  # or str(o) if you want exact string form
    # bytes are not JSON-safe either, so make them base64 or utf-8 if you must
    if isinstance(o, (bytes, bytearray)):
        return o.decode("utf-8", errors="replace")
    raise TypeError(f"Object of type {type(o).__name__} is not JSON serializable")

def dumps_jsonline(obj) -> bytes:
    # compact separators to save disk; ensure_ascii=False keeps unicode intact
    s = json.dumps(obj, separators=(",", ":"), ensure_ascii=False, default=_default_iso)
    return s.encode("utf-8")

def day_pairs(start: datetime, end: datetime):
    cur = start
    while cur < end:
        d0 = cur
        d1 = min(d0 + timedelta(days=1), end)
        yield d0, d1
        cur = d1
    print(day_pairs)

def gz_path_for(day: datetime) -> Path:
    p = BACKUP_ROOT / f"{day.year:04d}" / f"{day.month:02d}"
    p.mkdir(parents=True, exist_ok=True)
    return p / f"njordlink_{COMPONENT_NAME}_{day.date().isoformat()}.ndjson.gz"

def mql_for_window(day_start: datetime, day_end: datetime, skip: int, limit: int) -> List[Dict[str, Any]]:
    # Mirror your Viam Query UI style
    # If your account wants {$date: "..."} wrappers for time fields, swap them in.
    return [
        {
            "$match": {
                "component_name": COMPONENT_NAME,
                "time_received": {
                    "$gte": day_start,
                    "$lte": day_end
                },
            }
        },
        {"$sort": {"time_received": 1}},
        {"$skip": skip},
        {"$limit": limit},
    ]

async def connect() -> ViamClient:
    dial = DialOptions(
        credentials=Credentials(type="api-key", payload=API_KEY),
        auth_entity=API_KEY_ID
    )
    return await ViamClient.create_from_dial_options(dial)


def write_manifest_once():
    BACKUP_ROOT.mkdir(parents=True, exist_ok=True)
    mpath = BACKUP_ROOT / "manifest.json"
    if not mpath.exists():
        mpath.write_text(json.dumps({
            "source": "viam",
            "format": "ndjson+gzip",
            "chunking": "daily",
            "component_name": COMPONENT_NAME,
            "component_api": COMPONENT_API,
            "location_id": LOCATION_ID,
            "organization_id": ORG_ID,
            "export_started_at": datetime.now(timezone.utc).isoformat(),
            "version": 1
        }, indent=2))

async def dump_day_via_mql(client: ViamClient, day_start: datetime, day_end: datetime) -> int:
    data_client = client.data_client
    out_path = gz_path_for(day_start)
    total = 0
    skip = 0
    gz = None  # lazy-open only when we actually have data

    try:
        while True:
            pipeline = mql_for_window(day_start, day_end, skip=skip, limit=PAGE_SIZE)

            print(pipeline)

            serialized_mql_stages = [bson.encode(stage) for stage in pipeline]

            resp = await data_client.tabular_data_by_mql(
                organization_id=ORG_ID,
                mql_binary=serialized_mql_stages
            )

            print(len(resp))

            # normalize records
            if isinstance(resp, dict) and "data" in resp:
                records = resp["data"]
            elif resp is None:
                records = []
            else:
                records = list(resp)

            if not records:
                break

            # open file only when we have something to write
            if gz is None:
                gz = gzip.open(out_path, "ab")

            for rec in records:
                # Some SDK versions yield simple dicts; others yield objects with .data or .payload
                if isinstance(rec, dict):
                    payload = rec
                else:
                    payload = getattr(rec, "data", None) or getattr(rec, "payload", None) or rec

                gz.write(dumps_jsonline(payload))
                gz.write(b"\n")
                gz.write(b"\n")
                total += 1

            skip += len(records)
            time.sleep(SLEEP_BETWEEN_PAGES_SEC)

    finally:
        if gz is not None:
            gz.close()

    return total

# async def dump_day_via_mql(client: ViamClient, day_start: datetime, day_end: datetime) -> int:
    data_client = client.data_client
    out_path = gz_path_for(day_start)
    total = 0
    skip = 0

    with gzip.open(out_path, "ab") as gz:
        while True:
            pipeline = mql_for_window(day_start, day_end, skip=skip, limit=PAGE_SIZE)
            
            print(pipeline)

            serialized_mql_stages = [bson.encode(stage) for stage in pipeline]

            # SDK call: returns list-like payload (dicts or objects)
            resp = await data_client.tabular_data_by_mql(
                organization_id=ORG_ID,
                mql_binary=serialized_mql_stages
            )

            print(len(resp))

            # Normalize records defensively
            records = resp
            if hasattr(resp, "__iter__") and not isinstance(resp, dict):
                pass
            elif isinstance(resp, dict) and "data" in resp:
                records = resp["data"]
            else:
                records = list(resp) if resp else []

            if not records:
                break

            for rec in records:
                # Some SDK versions yield simple dicts; others yield objects with .data or .payload
                if isinstance(rec, dict):
                    payload = rec
                else:
                    payload = getattr(rec, "data", None) or getattr(rec, "payload", None) or rec

                gz.write(dumps_jsonline(payload))
                gz.write(b"\n")
                gz.write(b"\n")
                total += 1

            skip += len(records)
            time.sleep(SLEEP_BETWEEN_PAGES_SEC)

    return total

async def main():
    write_manifest_once()
    client = await connect()
    try:
        grand_total = 0
        for d0, d1 in day_pairs(START, END):
            print(f"Processing {d0} - {d1}")
            wrote = await dump_day_via_mql(client, d0, d1)
            print(f"{d0.date()}: {wrote} docs")
            grand_total += wrote

        # mark finished
        mpath = BACKUP_ROOT / "manifest.json"
        m = json.loads(mpath.read_text())
        m["export_finished_at"] = datetime.now(timezone.utc).isoformat()
        mpath.write_text(json.dumps(m, indent=2))
        print(f"All done, {grand_total} docs.")
    finally:
        print("Finishing")
        client.close()

if __name__ == "__main__":
    asyncio.run(main())
