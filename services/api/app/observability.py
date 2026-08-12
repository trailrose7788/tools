import json
import logging
import time
from uuid import uuid4

from fastapi import Request

logger = logging.getLogger("lectureai.http")


async def request_logging_middleware(request: Request, call_next):
    request_id = request.headers.get("x-request-id") or uuid4().hex
    started = time.perf_counter()
    response = None
    try:
        response = await call_next(request)
        return response
    finally:
        status_code = response.status_code if response else 500
        event = {
            "event": "http_request",
            "requestId": request_id,
            "method": request.method,
            "path": request.url.path,
            "statusClass": f"{status_code // 100}xx",
            "durationMs": round((time.perf_counter() - started) * 1000, 2),
        }
        logger.info(json.dumps(event, separators=(",", ":")))
        if response:
            response.headers["x-request-id"] = request_id
