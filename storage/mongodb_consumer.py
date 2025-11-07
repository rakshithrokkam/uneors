import json, os, time, ujson
import redis
from pymongo import MongoClient

REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")
MONGO_URL = os.getenv("MONGO_URL", "mongodb://localhost:27017/")
LIST = os.getenv("UNEORS_LIST", "uneors_events")

r = redis.Redis.from_url(REDIS_URL)
mongo = MongoClient(MONGO_URL)
db = mongo["uneors"]
events = db["events"]

def main():
    print("[consumer] waiting for events ...")
    while True:
        data = r.blpop(LIST, timeout=5)  # (list, item) or None
        if not data:
            continue
        _, raw = data
        try:
            doc = ujson.loads(raw)
            events.insert_one(doc)
            print("[consumer] saved:", {k: doc.get(k) for k in ("run_id","stage","kind")})
        except Exception as e:
            print("[consumer] error:", e)
        time.sleep(0.01)

if __name__ == "__main__":
    main()
