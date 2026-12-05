"""Создание дашборда DevOps exam через Grafana HTTP API (эквивалент ручного создания в UI)."""
import json
import secrets
import urllib.request

BASE = "http://127.0.0.1:13000"
PASS_FILE = "/Users/d.d.lyapunov/GolandProjects/MIREA/5c/devops/pr16/work/logs/grafana-admin-pass.log"


def api(method, path, user="admin", password="admin", payload=None):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(BASE + path, data=data, method=method)
    cred = f"{user}:{password}".encode()
    import base64
    req.add_header("Authorization", "Basic " + base64.b64encode(cred).decode())
    req.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(req) as r:
        return r.status, json.loads(r.read() or b"{}")


# 1. Смена начального пароля admin (требование методички). Пароль только в локальный лог.
new_pass = secrets.token_urlsafe(16)
try:
    st, _ = api("PUT", "/api/user/password", payload={"oldPassword": "admin", "newPassword": new_pass})
    print("password changed:", st)
    open(PASS_FILE, "w").write(new_pass + "\n")
    password = new_pass
except Exception as e:
    print("password change skipped:", e)
    password = open(PASS_FILE).read().strip()

PANEL_CPU = (
    'sum by (pod) (rate(container_cpu_usage_seconds_total'
    '{job="kubelet", namespace="devops16", container="web"}[1m])) * 100'
)
PANEL_RAM = (
    'sum by (pod) (container_memory_working_set_bytes'
    '{job="kubelet", namespace="devops16", container="web"}) / 1024 / 1024'
)

dash = {
    "title": "DevOps exam",
    "tags": ["devops16"],
    "time": {"from": "now-15m", "to": "now"},
    "refresh": "15s",
    "panels": [
        {
            "id": 1,
            "title": "CPU",
            "type": "timeseries",
            "datasource": {"type": "prometheus", "uid": "PBFA97CFB590B2093"},
            "fieldConfig": {"defaults": {"unit": "percent (0-100)", "custom": {}}, "overrides": []},
            "targets": [{"refId": "A", "expr": PANEL_CPU, "legendFormat": "{{pod}}"}],
            "gridPos": {"h": 8, "w": 12, "x": 0, "y": 0},
        },
        {
            "id": 2,
            "title": "RAM",
            "type": "timeseries",
            "datasource": {"type": "prometheus", "uid": "PBFA97CFB590B2093"},
            "fieldConfig": {"defaults": {"unit": "mibibytes", "custom": {}}, "overrides": []},
            "targets": [{"refId": "A", "expr": PANEL_RAM, "legendFormat": "{{pod}}"}],
            "gridPos": {"h": 8, "w": 12, "x": 12, "y": 0},
        },
    ],
}

st, resp = api("POST", "/api/dashboards/db", user="admin", password=password,
               payload={"dashboard": dash, "overwrite": True})
print("dashboard save:", st, resp.get("uid"), resp.get("url"))
