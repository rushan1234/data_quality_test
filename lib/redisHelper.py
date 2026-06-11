# -*- coding: utf-8 -*-
"""
Redis helper for data quality testing.
Supports reading/writing test data and checking cache consistency.
"""
import redis
from config import config


class RedisHelper:
    """Redis operations helper."""

    def __init__(self, host=None, port=None, db=0):
        self.host = host or config.redis_ip
        self.port = port or config.redis_port
        self.db = db
        self._pool = redis.ConnectionPool(
            host=self.host, port=self.port, db=self.db,
            decode_responses=True
        )

    @property
    def conn(self):
        return redis.Redis(connection_pool=self._pool)

    # ---- String operations ----
    def get(self, key):
        return self.conn.get(key)

    def set(self, key, value, ex=None):
        return self.conn.set(key, value, ex=ex)

    def delete(self, key):
        return self.conn.delete(key)

    def exists(self, key):
        return self.conn.exists(key)

    # ---- Hash operations ----
    def hget(self, name, key):
        return self.conn.hget(name, key)

    def hgetall(self, name):
        return self.conn.hgetall(name)

    def hset(self, name, key, value):
        return self.conn.hset(name, key, value)

    # ---- Set operations ----
    def smembers(self, name):
        return self.conn.smembers(name)

    def sadd(self, name, *values):
        return self.conn.sadd(name, *values)

    # ---- Sorted set operations ----
    def zrange(self, name, start, end, withscores=False):
        return self.conn.zrange(name, start, end, withscores=withscores)

    def zcard(self, name):
        return self.conn.zcard(name)

    # ---- Utility for data quality testing ----
    def compare_with_db(self, redis_key, db_value):
        """Compare a Redis value with a database value."""
        redis_value = self.get(redis_key)
        return {
            "redis_value": redis_value,
            "db_value": db_value,
            "match": str(redis_value) == str(db_value)
        }

    def check_key_freshness(self, key, max_age_seconds):
        """Check if a key's TTL indicates it has been refreshed recently."""
        ttl = self.conn.ttl(key)
        if ttl == -2:
            return {"exists": False, "fresh": False}
        if ttl == -1:
            return {"exists": True, "fresh": False, "reason": "no TTL set"}
        return {
            "exists": True,
            "ttl": ttl,
            "fresh": ttl > 0 and ttl <= max_age_seconds
        }
