# metrics/collectors.py

from prometheus_client import Counter, start_http_server

# Define a Prometheus counter for anomalies
ANOMALIES_TOTAL = Counter("anomalies_total", "Total number of anomalies detected")

def ensure_metrics_server(port: int = 8000):
    """
    Start a Prometheus metrics server if not already running.
    """
    try:
        start_http_server(port)
        print(f"✅ Prometheus metrics server running at http://localhost:{port}")
    except Exception as e:
        print(f"⚠️ Could not start metrics server: {e}")
