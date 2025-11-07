import json, time, os
import redis
import ujson as ujson  # fast encoder

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
r = redis.Redis.from_url(REDIS_URL)

def publish_event(event: dict, list_name: str = "uneors_events"):
    event.setdefault("ts", time.time())
    r.rpush(list_name, ujson.dumps(event))
