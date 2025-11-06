from datetime import datetime
import pytz

from influx_helpers import sanitise_field_keys

def parse_viam_result(result):
    # pprint.pprint(result)
        pgn = int(result['pgn'])
        src = int(result['src'])
        robot_id = result['robot_id']
        instance = result['Instance'] if 'Instance' in result else "unk"

        timestamp = datetime.strptime(result['timestamp'], "%d %b %y %H:%M %z")
        timestamp = timestamp.astimezone(pytz.utc)
        timestamp = timestamp.isoformat()
        # pprint.pprint(result)
        
        field_data = result.copy()
        del field_data['pgn']
        del field_data['src']
        del field_data['timestamp']
        del field_data['robot_id']
        if "Instance" in field_data:
            del field_data['Instance']

        sanitised_field_data = sanitise_field_keys(field_data)

        data = {
            'measurement': "COG_SOG_Rapid_129026",
            'pgn': pgn,
            'src': src,
            'instance': instance,
            'timestamp': timestamp,
            'robot_id': robot_id,
            'fields': sanitised_field_data
        }

        return data