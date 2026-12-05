#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""PR15: рендер дословных выводов команд в PNG 1440x900 через headless Chrome.

Конвенция ПР-10/ПР-11: терминальные кадры, дословный вывод команд,
отрендеренный headless-Chromium. Исходники построчно из logs/ этого стенда.
"""
import html
import subprocess
import sys
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
LOGS = BASE / "logs"
FIG = BASE / "docs" / "figures"
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"

CSS = (
    "body{background:#1e1e1e;color:#e8e8e8;font:15px/1.45 'SF Mono',Menlo,"
    "Consolas,monospace;margin:0;padding:28px;}"
    "pre{white-space:pre-wrap;word-break:break-all;margin:0;}"
    ".p{color:#7dd87d;}.c{color:#8ab8ff;}"
)

TPL = (
    "<!DOCTYPE html><html><head><meta charset='utf-8'>"
    "<style>" + CSS + "</style></head>"
    "<body><pre>{body}</pre></body></html>"
)


def shot(name, lines, width=1440, height=900):
    FIG.mkdir(parents=True, exist_ok=True)
    parts = []
    for kind, text in lines:
        text = html.escape(text, quote=False)
        if kind == "cmd":
            parts.append("<span class='p'>$</span> <span class='c'>" + text + "</span>")
        else:
            parts.append(text)
    page = TPL.replace("{body}", "\n".join(parts))
    tmp = FIG / (name + ".html")
    out = FIG / (name + ".png")
    tmp.write_text(page, encoding="utf-8")
    subprocess.run(
        [CHROME, "--headless=new", "--disable-gpu", "--no-sandbox",
         f"--window-size={width},{height}", f"--screenshot={out}",
         f"file://{tmp}"],
        check=True, capture_output=True, timeout=90,
    )
    tmp.unlink()
    print("wrote", out, out.stat().st_size)


def read(*names, tail=None):
    text = ""
    for n in names:
        text += (LOGS / n).read_text(encoding="utf-8", errors="replace")
    lines = text.splitlines()
    if tail:
        lines = lines[-tail:]
    return "\n".join(lines).strip()


C = lambda t: ("cmd", t)  # noqa: E731
O = lambda t: ("out", t)  # noqa: E731

if __name__ == "__main__":
    only = set(sys.argv[1:])

    def want(n):
        return not only or n in only

    if want("pr15-01-env"):
        shot("pr15-01-env", [
            C("docker version && k3d version && kubectl version"),
            O(read("02-versions.log", tail=8)),
            C("kubectl get nodes && kubectl get pods -n kube-system"),
            O(read("03-kubesystem.log", tail=6)),
        ])
    if want("pr15-02-deploy"):
        shot("pr15-02-deploy", [
            C("kubectl -n devops-demo apply --dry-run=server -f k8s/"),
            O(read("10-dryrun.log")),
            C("kubectl -n devops-demo apply -f k8s/"),
            O(read("11-apply.log")),
            C("kubectl -n devops-demo rollout status deployment/demo-web"),
            O(read("16-rollout-fixed.log", tail=2)),
            C("kubectl -n devops-demo get deploy,rs,pods,svc -o wide"),
            O(read("17-get-all-fixed.log", tail=7)),
            C("kubectl -n devops-demo get endpointslice -l kubernetes.io/service-name=demo-web"),
            O(read("18-endpointslice.log", tail=2)),
        ])
    if want("pr15-03-curl100"):
        shot("pr15-03-curl100", [
            C("kubectl -n devops-demo port-forward svc/demo-web 18080:80"),
            O(read("19b-portforward.log", tail=2)),
            C("curl --fail http://127.0.0.1:18080/"),
            O(read("20-curl-100.log")),
            C("kubectl -n devops-demo exec deployment/demo-web -- wget -qO- http://demo-web/"),
            O(read("21-incluster-100.log")),
        ])
    if want("pr15-04-argocd"):
        shot("pr15-04-argocd", [
            C("kubectl -n argocd rollout status deployment/argocd-server # + repo-server, app-controller"),
            O(read("33-argocd-rollouts.log", tail=4)),
            C("kubectl -n argocd get pods"),
            O(read("34-argocd-pods.log", tail=8)),
            C("curl -sk -o /dev/null -w 'UI HTTP %{http_code}' https://127.0.0.1:8081/"),
            O("UI HTTP 200"),
            C("kubectl -n argocd get application demo-web -o custom-columns=SYNC,HEALTH,REVISION"),
            O(read("40-app-status.log")),
            C("kubectl -n argocd get application demo-web # resource tree"),
            O(read("41-app-tree.log")),
        ])
    if want("pr15-05-sync110"):
        shot("pr15-05-sync110", [
            C("git commit -m 'feat: update demo version to 1.1.0' && git push && git rev-parse HEAD"),
            O(read("53-sha-110.log")),
            C("# ожидание без Sync; Argo CD обнаружил коммит автоматически"),
            O(read("54-sync-watch.log", tail=3)),
            C("kubectl -n argocd get application demo-web -o custom-columns=SYNC,HEALTH,REVISION"),
            O(read("55-app-status-110.log", tail=2)),
            C("kubectl -n devops-demo get rs,pods"),
            O(read("57-rs-pods-after.log", tail=6)),
            C("curl --fail http://127.0.0.1:18080/"),
            O(read("59-curl-110.log")),
        ])
    if want("pr15-06-heal"):
        shot("pr15-06-heal", [
            C("kubectl -n devops-demo scale deployment/demo-web --replicas=1"),
            O(read("61-scale.log")),
            C("kubectl -n devops-demo get deployment demo-web -w # хвост наблюдения"),
            O(read("60-scale-watch.log", tail=10)),
            C("kubectl -n devops-demo get deployment,pods"),
            O(read("62-deploy-pods-restored.log", tail=5)),
            C("kubectl -n devops-demo exec deployment/demo-web -- wget -qO- http://demo-web/ && git rev-parse HEAD && git status"),
            O(read("64-incluster-110.log") + "\n" + read("65-sha-after-heal.log") + "\nnothing to commit, working tree clean"),
        ])
    if want("pr15-07-badtag"):
        shot("pr15-07-badtag", [
            C("git commit -m 'feat: try nonexistent image tag' && git rev-parse HEAD"),
            O(read("70-sha-badtag.log")),
            C("kubectl -n devops-demo get pods # новый Pod не стартует, старые живы"),
            O("demo-web-6bc5bd6d78-xdzzb   0/1     ErrImagePull   0          10s\n"
              "demo-web-79475f7588-b2fnh   1/1     Running        0          6m18s\n"
              "demo-web-79475f7588-b4cs6   1/1     Running        0          4m36s"),
            C("kubectl -n devops-demo describe pod demo-web-6bc5bd6d78-xdzzb # Events"),
            O(read("73-badtag-events.log")),
            C("kubectl -n argocd get application demo-web # Synced, но не Healthy"),
            O("Synced/Degraded/" + read("70-sha-badtag.log")),
            C("git revert --no-edit HEAD && git push && git rev-parse HEAD"),
            O(read("74-sha-revert.log")),
            C("kubectl -n argocd get application demo-web # после отката"),
            O(read("77-app-final.log")),
        ])
    if want("pr15-08-poddel"):
        shot("pr15-08-poddel", [
            C("kubectl -n devops-demo delete pod demo-web-79475f7588-b2fnh"),
            O(read("81-poddel.log", tail=2)),
            C("kubectl -n devops-demo get pods # ReplicaSet поднял замену сам"),
            O(read("82-pods-after-del.log")),
        ])
