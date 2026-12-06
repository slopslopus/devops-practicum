"""Рендер терминальных логов в PNG 1440x900 через headless Chrome (практика ПР-11)."""
import html
import re
import subprocess
import sys

CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
FIG = "/Users/d.d.lyapunov/GolandProjects/MIREA/5c/devops/pr16/docs/figures"

CSS = ("body{background:#0d1117;margin:0;padding:28px;}"
       "pre{color:#e6edf3;font:15px/1.5 Menlo,monospace;white-space:pre-wrap;"
       "margin:0;} .g{color:#3fb950;} .d{color:#8b949e;}")


def clean(line):
    line = re.sub(r"\x1b\[[0-9;]*m", "", line)
    return line.rstrip()

def render(name, title, lines):
    body = "\n".join(html.escape(clean(ln)) for ln in lines if clean(ln))
    page = (f"<html><head><meta charset='utf-8'><style>{CSS}</style></head>"
            f"<body><pre><span class='g'>$ {html.escape(title)}</span>\n{body}</pre></body></html>")
    src = f"/tmp/fig-{name}.html"
    open(src, "w").write(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--hide-scrollbars",
                    f"--screenshot={FIG}/{name}.png", "--window-size=1440,900",
                    f"file://{src}"], check=True, capture_output=True)
    print("ok", name)


W = "/Users/d.d.lyapunov/GolandProjects/MIREA/5c/devops/pr16/work/logs"


def tail(path, n=22):
    return open(f"{W}/{path}").read().splitlines()[-n:]


render("pr16-01-tf-plan-apply", "terraform plan && terraform apply && terraform state list",
       tail("tf-plan1.log", 6) + ["..."] + tail("tf-apply1.log", 5) + ["..."]
       + tail("tf-state1.log", 2) + ["..."] + tail("tf-plan-nodrift.log", 3))

render("pr16-02-tf-drift-heal", "terraform plan -detailed-exitcode (drift) && apply && plan",
       tail("tf-plan-drift.log", 12) + ["DRIFT_EXIT:2", "..."]
       + tail("tf-apply-restore.log", 3) + ["..."] + tail("tf-plan-clean2.log", 2)
       + ["CLEAN_EXIT:0"] + tail("gh-description-restored.log", 1))

render("pr16-03-argocd-sync1", "Argo CD exam-web: Synced/Healthy, deploy, HTTP 1.0.0",
       tail("argocd-status1.log", 3) + ["..."] + tail("k8s-get1.log", 12)
       + ["..."] + tail("http-v1.log", 1) + tail("pod-v1.log", 1))

render("pr16-06-argocd-sync2", "Argo CD exam-web: новая ревизия, 2 Pod, HTTP 1.2.0",
       tail("argocd-status2.log", 3) + ["..."] + tail("k8s-get2.log", 9)
       + ["..."] + tail("http-v2.log", 1))

render("pr16-08-selfheal", "kubectl scale --replicas=1, самовосстановление 2/2",
       tail("selfheal-scale.log", 8))
