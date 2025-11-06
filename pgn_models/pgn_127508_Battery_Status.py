from datetime import datetime
import pytz

# from dataclasses import dataclass

# @dataclass
# class PGN_127508_Battery_Status():
#     pgn: int = 127508
#     source: int
#     timestamp: str

#     instance: int
#     voltage: float
#     current: float
#     temperature: float
#     description: str
#     sid: int

def parse_pgn_127508(result):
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
        
        result_data = result.copy()
        del result_data['pgn']
        del result_data['src']
        del result_data['Instance']
        del result_data['timestamp']
        del result_data['robot_id']

        if src == 60:
                instance = bank_name

        data = {
            'measurement': "Battery_Status_127508",
            'pgn': pgn,
            'src': src,
            'instance': instance,
            'timestamp': timestamp,
            'robot_id': robot_id,
            'fields': result_data
        }

        return data