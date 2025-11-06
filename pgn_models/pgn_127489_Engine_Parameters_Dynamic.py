from datetime import datetime
import pytz

from influx_helpers import sanitise_field_keys

def parse_pgn_127489(result):
    # pprint.pprint(result)
        pgn = int(result['pgn'])
        src = int(result['src'])
        robot_id = result['robot_id']
        instance = result['Instance'] if result['Instance'] is not None else "unk"
        if instance == "Single Engine or Dual Engine Port":
            engine_side = "Port"
        elif instance == "Dual Engine Starboard":
            engine_side = "Starboard"

        timestamp = datetime.strptime(result['timestamp'], "%d %b %y %H:%M %z")
        timestamp = timestamp.astimezone(pytz.utc)
        timestamp = timestamp.isoformat()
        # pprint.pprint(result)
        
        field_data = result.copy()
        del field_data['pgn']
        del field_data['src']
        del field_data['Instance']
        del field_data['timestamp']
        del field_data['robot_id']

        sanitised_field_data = sanitise_field_keys(field_data)

        data = {
            'measurement': "Engine_Parameters_Dynamic_127489",
            'pgn': pgn,
            'src': src,
            'instance': engine_side,
            'timestamp': timestamp,
            'robot_id': robot_id,
            'fields': sanitised_field_data
        }

        return data