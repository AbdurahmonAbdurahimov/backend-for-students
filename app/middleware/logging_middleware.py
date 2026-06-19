import time
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response
from app.core.logging import logger


class LoggingMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        start = time.perf_counter()
        logger.info(f"→ {request.method} {request.url.path}")
        try:
            response = await call_next(request)
        except Exception as exc:
            logger.exception(f"Unhandled error on {request.method} {request.url.path}: {exc}")
            raise
        elapsed_ms = (time.perf_counter() - start) * 1000
        logger.info(
            f"← {request.method} {request.url.path} | {response.status_code} | {elapsed_ms:.1f}ms"
        )
        return response
