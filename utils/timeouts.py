from concurrent.futures import ThreadPoolExecutor, TimeoutError as _TimeoutError
from typing import Any, Callable, Optional


def with_timeout(fn: Callable[..., Any], *args, timeout: Optional[float] = None, fallback: Optional[Callable[[], Any]] = None, **kwargs) -> Any:
    """
    Run a function with a hard timeout. If it doesn't finish in time, return fallback() if provided
    else raise TimeoutError.

    Example:
        result = with_timeout(long_call, arg1, timeout=10, fallback=lambda: default)
    """
    if timeout is None or timeout <= 0:
        return fn(*args, **kwargs)

    # Do not use ThreadPoolExecutor as a context manager here. Its implicit
    # shutdown(wait=True) waits for a timed-out network call to finish, which
    # defeats this helper's timeout and can stall the API request indefinitely.
    executor = ThreadPoolExecutor(max_workers=1)
    future = executor.submit(fn, *args, **kwargs)
    try:
        return future.result(timeout=timeout)
    except _TimeoutError:
        future.cancel()
        if fallback is not None:
            return fallback()
        raise TimeoutError(f"Function {getattr(fn, '__name__', 'unknown')} timed out after {timeout}s")
    finally:
        executor.shutdown(wait=False, cancel_futures=True)
