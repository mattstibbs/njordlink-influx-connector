from datetime import datetime
import pytz

# from dataclasses import dataclass

# @dataclass
# class PGN_127505_Fluid_Level():
#     pgn: int = 127505
#     source: int
#     timestamp: str

#     instance: int
#     level: float
#     capacity: float
#     type: int
#     description: str

def parse_pgn_127505(result):
    # pprint.pprint(result)
        pgn = int(result['pgn'])
        src = int(result['src'])
        robot_id = result['robot_id']
        instance = int(result['Instance']) if result['Instance'] is not None else "unk"

        timestamp = datetime.strptime(result['timestamp'], "%d %b %y %H:%M %z")
        timestamp = timestamp.astimezone(pytz.utc)
        timestamp = timestamp.isoformat()
        # pprint.pprint(result)
        
        result_data = result.copy()
        del result_data['pgn']
        del result_data['src']
        del result_data['Instance']
        del result_data['timestamp']
        del result_data['robot_id']

        data = {
            'measurement': "Tank_Level_127505",
            'pgn': pgn,
            'src': src,
            'instance': instance,
            'timestamp': timestamp,
            'robot_id': robot_id,
            'fields': result_data
        }

        return data