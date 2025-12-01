import time
from collections import OrderedDict
from threading import RLock


class CacheEntry:
    __slots__ = ("value", "expires_at")
    def __init__(self, value, expires_at):
        self.value = value
        self.expires_at = expires_at


class LruTtlCache:
    """Simple LRU + TTL cache.

    Not optimized for huge sizes; sufficient for this capstone.
    Thread-safe via a coarse RLock.
    """

    def __init__(self, maxsize: int = 128, ttl: float = 600.0):
        self.maxsize = maxsize
        self.ttl = ttl
        self._lock = RLock()
        self._store: OrderedDict[str, CacheEntry] = OrderedDict()
        self.hits = 0
        self.misses = 0

    def _now(self) -> float:
        return time.time()

    def _purge_expired(self):
        now = self._now()
        remove_keys = [k for k, entry in self._store.items() if entry.expires_at < now]
        for k in remove_keys:
            self._store.pop(k, None)

    def get(self, key: str):
        with self._lock:
            self._purge_expired()
            entry = self._store.get(key)
            if not entry:
                self.misses += 1
                return None
            # move to end (recently used)
            self._store.move_to_end(key)
            self.hits += 1
            return entry.value

    def set(self, key: str, value):
        with self._lock:
            self._purge_expired()
            if key in self._store:
                self._store.move_to_end(key)
            self._store[key] = CacheEntry(value, self._now() + self.ttl)
            # Evict LRU if size exceeded
            while len(self._store) > self.maxsize:
                self._store.popitem(last=False)

    def stats(self):
        with self._lock:
            return {
                "size": len(self._store),
                "hits": self.hits,
                "misses": self.misses,
                "hit_ratio": round(self.hits / (self.hits + self.misses), 3) if (self.hits + self.misses) else 0.0,
            }


GLOBAL_CACHE = LruTtlCache(maxsize=256, ttl=600.0)

def cache_key(prefix: str, *parts):
    norm = [prefix]
    for p in parts:
        if isinstance(p, str):
            norm.append(p.strip().lower())
        else:
            norm.append(str(p))
    return "::".join(norm)
