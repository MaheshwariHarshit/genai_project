# FILE: src/app/core/cache.py
from cachetools import TTLCache
ai_cache = TTLCache(maxsize=2048, ttl=60*60*24)
