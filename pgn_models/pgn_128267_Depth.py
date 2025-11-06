from datetime import datetime
import pytz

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
        
        result_data = result.copy()
        del result_data['pgn']
        del result_data['src']
        if 'Instance' in result:
            del result_data['Instance']
        del result_data['timestamp']
        del result_data['robot_id']

        data = {
            'measurement': "Depth_128267",
            'pgn': pgn,
            'src': src,
            'instance': instance,
            'timestamp': timestamp,
            'robot_id': robot_id,
            'fields': result_data
        }

        return data