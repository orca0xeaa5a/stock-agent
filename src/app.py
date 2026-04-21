import json
import logging
from stock_data import get_stock_data
from stock_news import get_stock_news
from stock_opinions import get_stock_opinions

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def create_response(event, response_body, http_status=200):
    response = {
        "actionGroup": event.get("actionGroup", ""),
        "apiPath": event.get("apiPath", ""),
        "httpMethod": event.get("httpMethod", ""),
        "httpStatusCode": http_status,
        "responseBody": {
            "application/json": {
                "body": json.dumps(response_body, ensure_ascii=False)
            }
        }
    }
    if "sessionAttributes" in event:
        response["sessionAttributes"] = event["sessionAttributes"]
    if "promptSessionAttributes" in event:
        response["promptSessionAttributes"] = event["promptSessionAttributes"]
        
    return {
        "messageVersion": "1.0",
        "response": response
    }

def get_query(event):
    parameters = event.get('parameters', [])
    params_dict = {p['name']: p['value'] for p in parameters}
    return params_dict.get('query', ''), params_dict

def info_handler(event, context):
    logger.info(f"Received info event: {json.dumps(event)}")
    try:
        query, params = get_query(event)
        n_days = int(params.get('n_days', 5))
        data = get_stock_data(query, n_days)
        return create_response(event, data)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return create_response(event, {"error": str(e)}, 500)

def news_handler(event, context):
    logger.info(f"Received news event: {json.dumps(event)}")
    try:
        query, _ = get_query(event)
        data = get_stock_news(query)
        return create_response(event, data)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return create_response(event, {"error": str(e)}, 500)

def opinions_handler(event, context):
    logger.info(f"Received opinions event: {json.dumps(event)}")
    try:
        query, _ = get_query(event)
        data = get_stock_opinions(query)
        return create_response(event, data)
    except Exception as e:
        logger.error(f"Error: {e}", exc_info=True)
        return create_response(event, {"error": str(e)}, 500)
