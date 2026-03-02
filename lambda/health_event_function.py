import json
import os
import logging
from datetime import datetime, timezone

logger = logging.getLogger()
logger.setLevel(logging.INFO)

# CORS headers for all answers
CORS_HEADERS = {
    'Content-Type': 'application/json',
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'Content-Type',
    'Access-Control-Allow-Methods': 'GET,POST,OPTIONS'
}

def lambda_handler(event, context):
    http_method = event.get('httpMethod', '')
    path = event.get('path', '')

    # Manage preflight options
    if http_method == 'OPTIONS':
        return {
            'statusCode': 200,
            'headers': CORS_HEADERS,
            'body': json.dumps({'message': 'CORS OK'})
        }

    if http_method == 'GET' and path == '/health':
        return handle_health(context)
    elif http_method == 'POST' and path == '/event':
        return handle_event(event)
    else:
        return {
            'statusCode': 404,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': 'Endpoint not found'})
        }

def handle_health(context):
    response_body = {
        'application_name': os.environ.get('APP_NAME', 'Unknown'),
        'student_name':     os.environ.get('STUDENT_NAME', 'Unknown'),
        'student_id':       os.environ.get('STUDENT_ID', 'Unknown'),
        'environment':      os.environ.get('ENVIRONMENT', 'dev'),
        'lambda_memory_mb': os.environ.get('AWS_LAMBDA_FUNCTION_MEMORY_SIZE', 'Unknown'),
        'timestamp':        datetime.now(timezone.utc).isoformat()
    }

    logger.info(json.dumps({
        'event_type': 'HEALTH_CHECK',
        'status': 'OK',
        'timestamp': response_body['timestamp']
    }))

    return {
        'statusCode': 200,
        'headers': CORS_HEADERS,
        'body': json.dumps(response_body)
    }

def handle_event(event):
    timestamp = datetime.now(timezone.utc).isoformat()

    try:
        body = json.loads(event.get('body', '{}'))
    except json.JSONDecodeError:
        logger.error(json.dumps({
            'event_type': 'EVENT_RECEIVED',
            'status': 'ERROR',
            'reason': 'Invalid JSON body',
            'timestamp': timestamp
        }))
        return {
            'statusCode': 400,
            'headers': CORS_HEADERS,
            'body': json.dumps({'error': 'Invalid JSON body'})
        }

    required_fields = ['event_type', 'message']
    missing = [f for f in required_fields if f not in body]

    if missing:
        logger.warning(json.dumps({
            'event_type': 'EVENT_RECEIVED',
            'status': 'VALIDATION_ERROR',
            'missing_fields': missing,
            'timestamp': timestamp
        }))
        return {
            'statusCode': 400,
            'headers': CORS_HEADERS,
            'body': json.dumps({
                'error': 'Missing required fields',
                'missing_fields': missing,
                'required': required_fields
            })
        }

    logger.info(json.dumps({
        'event_type': 'EVENT_RECEIVED',
        'status': 'SUCCESS',
        'payload': body,
        'timestamp': timestamp
    }))

    return {
        'statusCode': 200,
        'headers': CORS_HEADERS,
        'body': json.dumps({
            'message': 'Event received successfully',
            'timestamp': timestamp
        })
    }