import json
from functools import wraps
from common.context import run_id_var
from observers.redis_publisher import publish_event

def track_provenance(stage_name: str):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            result = fn(*args, **kwargs)
            run_id = run_id_var.get()
            event = {
                "run_id": run_id,
                "stage": stage_name,
                "kind": "provenance",
                "inputs_preview": str(args[:1]),
                "outputs_preview": str(type(result)),
            }
            publish_event(event)
            return result
        return wrapper
    return deco
