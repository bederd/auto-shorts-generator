import time
from functools import wraps
from core.utils.logger import get_logger

logger = get_logger(__name__)

def retry_on_exception(retries: int = 3, delay_sec: float = 1.0):
    """Simple retry decorator for flaky network/API dependencies."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            last_err = None
            for attempt in range(1, retries + 1):
                try:
                    return func(*args, **kwargs)
                except Exception as e:
                    last_err = e
                    logger.warning(f"Attempt {attempt}/{retries} failed for {func.__name__}: {e}")
                    if attempt < retries:
                        time.sleep(delay_sec)
            raise last_err
        return wrapper
    return decorator
