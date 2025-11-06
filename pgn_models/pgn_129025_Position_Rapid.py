from datetime import datetime
from dataclasses import dataclass
import pytz

def parse_viam_result(result):
        pgn = int(result['pgn'])
        src = int(result['src'])
        robot_id = result['robot_id']
        instance = result['Instance'] if 'Instance' in result else "unk"

        timestamp = datetime.strptime(result['timestamp'], "%d %b %y %H:%M %z")
        timestamp = timestamp.astimezone(pytz.utc)
        timestamp = timestamp.isoformat()
        
        field_data = result.copy()
        del field_data['pgn']
        del field_data['src']
        del field_data['timestamp']
        del field_data['robot_id']
        if 'Instance' in field_data:
                del field_data['Instance']

        data = {
            'measurement': "Position_Rapid_129025",
            'pgn': pgn,
            'src': src,
            'instance': instance,
            'timestamp': timestamp,
            'robot_id': robot_id,
            'fields': field_data
        }

        return data

def parse_viam_result_sensor_json(result):
        pgn = int(result['pgn'])
        src = int(result['src'])
        robot_id = result['robot_id']
        instance = result['Instance'] if 'Instance' in result else "unk"

        timestamp = result['timestamp']
        
        field_data = result.copy()
        del field_data['pgn']
        del field_data['src']
        del field_data['timestamp']
        del field_data['robot_id']
        if 'Instance' in field_data:
                del field_data['Instance']

        data = {
            'measurement': "Position_Rapid_129025",
            'pgn': pgn,
            'src': src,
            'instance': instance,
            'timestamp': timestamp,
            'robot_id': robot_id,
            'fields': field_data
        }
        return data