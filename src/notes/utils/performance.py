"""
Utility functions for debouncing and performance optimization.
"""

import threading
from typing import Callable, Any


class Debouncer:
    """Debounce function calls to reduce unnecessary executions."""

    def __init__(self, wait_ms: int = 300):
        """
        Initialize debouncer.

        Args:
            wait_ms: Milliseconds to wait before executing
        """
        self.wait_ms = wait_ms
        self._timer = None
        self._lock = threading.Lock()

    def debounce(self, func: Callable, *args, **kwargs) -> None:
        """
        Debounce a function call.

        Args:
            func: Function to call
            *args: Positional arguments for func
            **kwargs: Keyword arguments for func
        """
        with self._lock:
            if self._timer is not None:
                self._timer.cancel()

            self._timer = threading.Timer(
                self.wait_ms / 1000.0, func, args=args, kwargs=kwargs
            )
            self._timer.start()

    def cancel(self) -> None:
        """Cancel any pending debounced call."""
        with self._lock:
            if self._timer is not None:
                self._timer.cancel()
                self._timer = None


class Cache:
    """Simple cache for storing computed values."""

    def __init__(self):
        self._cache = {}
        self._dirty = set()

    def get(self, key: str) -> Any:
        """Get value from cache."""
        return self._cache.get(key)

    def set(self, key: str, value: Any) -> None:
        """Set value in cache."""
        self._cache[key] = value
        if key in self._dirty:
            self._dirty.remove(key)

    def invalidate(self, key: str = None) -> None:
        """Invalidate cache entry or entire cache."""
        if key is None:
            self._cache.clear()
            self._dirty.clear()
        else:
            if key in self._cache:
                del self._cache[key]
            if key in self._dirty:
                self._dirty.remove(key)

    def is_valid(self, key: str) -> bool:
        """Check if cache entry is valid."""
        return key in self._cache and key not in self._dirty
