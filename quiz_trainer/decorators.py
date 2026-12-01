"""A small decorator used by the game."""
import time
from collections.abc import Callable
from functools import wraps
from typing import Any


def timed(func: Callable) -> Callable:
    """Measure how long each call of func takes, in seconds.

    The time of the last call is kept in ``func.last_seconds``.
    """
    @wraps(func)
    def wrapper(*args, **kwargs) -> Any:
        started = time.perf_counter()
        try:
            return func(*args, **kwargs)
        finally:
            wrapper.last_seconds = time.perf_counter() - started

    wrapper.last_seconds = 0.0
    return wrapper
