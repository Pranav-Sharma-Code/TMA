"""Redis cache helpers.

WHAT: small functions to read/write/delete cached JSON data in Redis.
WHY : the trek list is read very often but changes rarely; serving it from
      Redis (memory) is faster than querying SQLite every time.
HOW : values are stored as JSON strings with an expiry (TTL). If Redis is down
      every function quietly does nothing, so the app still works from the DB
      ("fail open").

RULE: never use cached data to decide if a booking is allowed - the booking
      route always re-checks slots in the database.
"""
import json

import redis
from flask import current_app

_client = None   # one shared Redis connection, created on first use


def _redis():
    """WHAT: return the Redis client.
    WHY : connecting is slow, so we connect once and reuse it.
    HOW : lazily create it (Redis on this computer, default port) the first time it is needed."""
    global _client
    if _client is None:
        _client = redis.Redis(host="localhost", port=6379, db=0,
                              decode_responses=True, socket_connect_timeout=1)
    return _client


def cache_get(key):
    """WHAT: read a cached value. HOW: GET key -> JSON decode.
    Returns None if the key is missing, expired, or Redis is unavailable."""
    try:
        raw = _redis().get(key)
        return json.loads(raw) if raw else None
    except redis.RedisError:
        return None


def cache_set(key, value, ttl=None):
    """WHAT: store a value with an expiry.
    WHY : expiry guarantees stale data disappears on its own (requirement).
    HOW : SETEX = SET + EXpire in one command."""
    try:
        _redis().setex(key, ttl or current_app.config["CACHE_TTL_SECONDS"], json.dumps(value))
    except redis.RedisError:
        pass


def cache_invalidate(*keys):
    """WHAT: delete cached keys.
    WHY : when a trek or its slots change, the cached list is now wrong; deleting
          it forces the next request to rebuild it from the DB.
    HOW : called after every trek create/update/status/slot/booking change."""
    try:
        if keys:
            _redis().delete(*keys)
    except redis.RedisError:
        pass


def cached(key, loader, ttl=None):
    """WHAT: "cache-aside" helper - return cached value, or build and cache it.
    HOW : 1. try Redis  2. on a miss call loader() (a DB query)  3. save result
          with TTL  4. return it."""
    hit = cache_get(key)
    if hit is not None:
        return hit
    value = loader()
    cache_set(key, value, ttl)
    return value
