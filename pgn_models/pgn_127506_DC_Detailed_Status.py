from datetime import datetime
import pytz

from influx_helpers import sanitise_field_keys

def parse_viam_result(result):
    # pprint.pprint(result)
        pgn = int(result['pgn'])
        src = int(result['src'])
        robot_id = result['robot_id']
        instance = int(result['Instance']) if result['Instance'] is not None else "unk"

        instance_map = {
                0: "Domestic",
                1: "Generator",
                2: "Engine",
                3: "Bow Thruster",
                4: "Stern Thruster"
        }

        bank_name = instance_map[instance]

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

        if src == 60:
                instance = bank_name

        sanitised_field_data = sanitise_field_keys(field_data)

        data = {
            'measurement': "DC_Detailed_Status_127506",
            'pgn': pgn,
            'src': src,
            'instance': instance,
            'timestamp': timestamp,
            'robot_id': robot_id,
            'fields': sanitised_field_data
        }

        return data