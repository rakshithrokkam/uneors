import uuid, numpy as np
from sklearn.datasets import load_iris
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from common.context import run_id_var
from observers.logger import log_event
from observers.provenance_tracker import track_provenance
from observers.redis_publisher import publish_event
from metrics.collectors import ensure_metrics_server, PIPELINE_RUNS, STAGE_DURATION, MODEL_ACCURACY

@log_event("load_data")
@track_provenance("load_data")
def load_data():
    X, y = load_iris(return_X_y=True)
    return X, y

@log_event("split_data")
def split_data(X, y):
    return train_test_split(X, y, test_size=0.2, random_state=42)

@log_event("train_model")
def train_model(X_train, y_train):
    model = RandomForestClassifier(n_estimators=100, random_state=42)
    model.fit(X_train, y_train)
    return model

@log_event("evaluate")
def evaluate(model, X_test, y_test):
    acc = float(model.score(X_test, y_test))
    MODEL_ACCURACY.set(acc)
    return acc

def main():
    ensure_metrics_server(8000)  # /metrics
    run_id = str(uuid.uuid4())
    run_id_var.set(run_id)
    PIPELINE_RUNS.inc()

    X, y = load_data()
    X_train, X_test, y_train, y_test = split_data(X, y)
    model = train_model(X_train, y_train)
    acc = evaluate(model, X_test, y_test)

    # Emit a custom metric event (also goes to Mongo later)
    publish_event({"run_id": run_id, "kind": "metric", "metric": "accuracy", "value": acc})

    # Optional: duration histogram example for the last stage
    STAGE_DURATION.labels(stage="evaluate").observe(0.001)

    print(f"[UNEORS] run_id={run_id} accuracy={acc:.3f}")

if __name__ == "__main__":
    main()
