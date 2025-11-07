import time
from statistics import mean
from pymongo import MongoClient
from metrics.collectors import ensure_metrics_server, ANOMALIES_TOTAL

client = MongoClient("mongodb://localhost:27017/")
coll = client["uneors"]["events"]

def rolling_accuracy(window=5):
    cur = coll.find({"kind":"metric","metric":"accuracy"}, sort=[("_id", -1)], limit=window)
    vals = [doc["value"] for doc in cur]
    return vals[::-1]  # chronological

def main():
    ensure_metrics_server(8001)  # separate port for this process if desired
    print("[anomaly] watching accuracy ...")
    baseline = None

    while True:
        vals = rolling_accuracy(window=5)
        if len(vals) >= 3:
            avg = mean(vals[:-1])  # prior mean
            latest = vals[-1]
            if baseline is None:
                baseline = avg

            # Simple rule: alert if latest < (baseline - 0.1)
            if latest < (baseline - 0.1):
                ANOMALIES_TOTAL.inc()
                print(f"[anomaly] ALERT: accuracy drop. latest={latest:.3f} baseline={baseline:.3f}")
        time.sleep(3)

if __name__ == "__main__":
    main()
