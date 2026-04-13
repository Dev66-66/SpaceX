import logging
import json
from datetime import datetime

def get_logger(name: str) -> logging.Logger:
    logger = logging.getLogger(name)
    if not logger.handlers:
        handler = logging.StreamHandler()
        fmt = logging.Formatter(
            "[%(asctime)s] %(levelname)s %(name)s: %(message)s",
            datefmt="%H:%M:%S"
        )
        handler.setFormatter(fmt)
        logger.addHandler(handler)
        logger.setLevel(logging.DEBUG)
    return logger


def log_request(logger: logging.Logger, method: str, url: str, **kwargs):
    logger.debug(f"→ {method.upper()} {url}")
    if kwargs.get("params"):
        logger.debug(f"  params: {kwargs['params']}")
    if kwargs.get("json"):
        logger.debug(f"  body:   {json.dumps(kwargs['json'], ensure_ascii=False)}")


def log_response(logger: logging.Logger, response):
    logger.debug(f"← {response.status_code} ({response.elapsed.total_seconds():.3f}s)")
    try:
        body = response.json()
        preview = json.dumps(body, ensure_ascii=False)[:300]
        logger.debug(f"  body:   {preview}{'...' if len(str(body)) > 300 else ''}")
    except Exception:
        logger.debug(f"  body:   {response.text[:200]}")
