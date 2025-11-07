import time, json, logging, uuid
from functools import wraps
from common.context import run_id_var
from observers.redis_publisher import publish_event

logging.basicConfig(level=logging.INFO)

def log_event(stage_name: str):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            start = time.perf_counter()
            result = fn(*args, **kwargs)
            dur = time.perf_counter() - start
            run_id = run_id_var.get() or str(uuid.uuid4())

            payload = {
                "run_id": run_id,
                "stage": stage_name,
                "duration_s": round(dur, 6),
                "kind": "stage_metric",
            }
            publish_event(payload)
            logging.info(json.dumps({"msg":"stage_done", **payload}))
            return result
        return wrapper
    return deco
