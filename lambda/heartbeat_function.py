import json
import logging
from datetime import datetime, timezone
import time

# Configure logger
logger = logging.getLogger()
logger.setLevel(logging.INFO)

def lambda_handler(event, context):
    
    # Record start time
    start_time = time.time()
    timestamp = datetime.now(timezone.utc).isoformat()
    
    # Initial heartbeat log
    logger.info(json.dumps({
        'event_type': 'HEARTBEAT',
        'status': 'STARTED',
        'timestamp': timestamp,
        'triggered_by': 'EventBridge Scheduled Rule'
    }))
    

    # Calculate duration
    end_time = time.time()
    duration_ms = round((end_time - start_time) * 1000, 2)
    
    # Final log with duration
    logger.info(json.dumps({
        'event_type': 'HEARTBEAT',
        'status': 'COMPLETED',
        'timestamp': datetime.now(timezone.utc).isoformat(),
        'execution_duration_ms': duration_ms,
        'message': 'Service is alive and running'
    }))
    
    return {
        'statusCode': 200,
        'body': json.dumps({
            'message': 'Heartbeat executed successfully',
            'timestamp': timestamp,
            'duration_ms': duration_ms
        })
    }