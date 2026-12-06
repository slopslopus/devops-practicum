# -*- coding: utf-8 -*-
"""Отчёт по практической работе № 15. Kubernetes и GitOps."""
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, "/Users/d.d.lyapunov/.omp/agent/skills/gost-report/scripts")
sys.path.insert(0, "/Users/d.d.lyapunov/GolandProjects/MIREA/5c/devops")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from report_text import (  # noqa: E402
    CONCLUSION_TEXT,
    ENV_ROWS,
    EXTRA_TEXT,
    INTRO_TEXT,
    QUESTIONS_TEXT,
    REPORT_META,
    REPO_URL,
    SELF_TEXT,
    TABLE6_ROWS,
    TASK1_TEXT,
    TASK2_TEXT,
    TASK3_TEXT,
    TASK4_TEXT,
)

from devops_title import DevopsReport, devops_title  # noqa: E402
import gost_report as _gr  # noqa: E402
_gr._TITLE_TOP_GAP = 2
_gr._TITLE_MID_GAP = 5
BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "docs" / "figures"

r = DevopsReport(
    devops_title(
        work_type=REPORT_META["work_type"],
        work_number=REPORT_META["work_number"],
        topic=REPORT_META["topic"],
        student_name=REPORT_META["student_name"],
        student_group=REPORT_META["student_group"],
        teacher_name=REPORT_META["teacher_name"],
        teacher_label=REPORT_META["teacher_label"],
        year=REPORT_META["year"],
        discipline=REPORT_META["discipline"],
        department=REPORT_META["department"],
    )
)

r.toc_static(
    [
        (1, "Введение", 3),
        (1, "1 Подготовка окружения и кластер", 4),
        (1, "2 Задание 1. Deployment и Service", 6),
        (1, "3 Задание 2. Установка и настройка Argo CD", 10),
        (1, "4 Задание 3. Автоматическое обновление из Git", 13),
        (1, "5 Задание 4. Дрейф и self-heal", 14),
        (1, "6 Самостоятельная работа. Несуществующий тег образа", 15),
        (1, "7 Факультативное задание. Самовосстановление Pod", 17),
        (1, "Ответы на контрольные вопросы", 18),
        (1, "Заключение", 19),
        (1, "Список использованных источников", 20),
        (1, "Соответствие условиям перед сдачей", 22),
        (1, "Примечание о стенде", 23),
    ]
)
r.h1("Введение", center=True)
for para in INTRO_TEXT:
    r.text(para)
r.text(
    "Манифесты и история коммитов лежат в публичном репозитории "
    "https://github.com/slopslopus/devops-gitops, ветка main. Номера коммитов "
    "ниже сверены с выводом git log."
)

r.h1("1 Подготовка окружения и кластер")
r.text(
    "Кластер создан одной командой k3d с образом rancher/k3s:v1.35.9-k3s1, "
    "API на 127.0.0.1:6550, Traefik и ServiceLB отключены, контекст "
    "k3d-devops15 проверяется перед каждой серией команд."
)
t_env = r.table(ENV_ROWS, "Стенд и версии компонентов")
r.text(f"Состав стенда и результаты проверок собраны {r.ref.in_table(t_env)}.")
f01 = r.figure(FIG / "pr15-01-env.png", "Версии, узел и системные Pod")
r.text(f"Версии клиента и сервера, узел Ready и системные Pod видны {r.ref.on_figure(f01)}.")
r.text(
    "Образ nginx:1.31.10-alpine загружен в Docker, штатный k3d image import "
    "упал с ошибкой ctr о дайджесте, поэтому образ перенесён в containerd k3s "
    "прямым импортом tar через ctr. Проверка ctr images ls показала образ "
    "на месте, дальнейшие раскатки это подтвердили."
)
r.text(
    "Репозиторий создан публичным, fetch идёт по SSH, push по HTTPS, "
    "локальный email репозитория задан в формате noreply GitHub. Порт 8080 "
    "на машине занял соседний стенд, проброс приложения поднят на 18080, "
    "методичка такой перенос разрешает."
)

r.h1("2 Задание 1. Deployment и Service")
r.task("Задание 1. Описать Deployment и Service в YAML и проверить ответы приложения.")
lst_dep = r.listing(
    subprocess.check_output(
        ["git", "-C", str(BASE / "devops-gitops"), "show", "94dd452:k8s/deployment.yml"],
        text=True,
    ),
    "Манифест Deployment demo-web на коммите 94dd452",
)
r.text(
    f"Шаблон Pod, селектор и число реплик заданы {r.ref.on_listing(lst_dep)}. "
    "Единственное отступление от печатного текста методички: перенос после "
    "знака перенаправления в команде printf убран в одну строку, потому что "
    "sh образа nginx:1.31.10-alpine отвечает на разрыв syntax error "
    "и Pod уходит в CrashLoopBackOff. Лог первой попытки сохранён, "
    "после правки rollout завершился штатно."
)
lst_svc = r.listing(
    (BASE / "devops-gitops" / "k8s" / "service.yml").read_text(encoding="utf-8"),
    "Манифест Service demo-web",
)
r.text(
    f"Метка app: demo-web совпадает в шаблоне, селекторе Deployment "
    f"и селекторе Service {r.ref.on_listing(lst_svc)}."
)
for para in TASK1_TEXT[1:]:
    r.text(para)
f02 = r.figure(FIG / "pr15-02-deploy.png", "Применение манифестов и готовность 2/2")
r.text(f"Сухая проверка, применение, rollout и две конечные точки показаны {r.ref.on_figure(f02)}.")
f03 = r.figure(FIG / "pr15-03-curl100.png", "Ответ версии 1.0.0 двумя путями")
r.text(f"Ответ через проброс и через ClusterIP совпал {r.ref.on_figure(f03)}.")
r.text("Манифесты зафиксированы коммитом 94dd452 и отправлены в main.")

r.h1("3 Задание 2. Установка и настройка Argo CD")
r.task("Задание 2. Установить Argo CD и подключить репозиторий с автосинхронизацией.")
d_scheme = r.diagram(
    "digraph { rankdir=LR "
    "git [label=\"GitHub main, k8s/\"]; argo [label=\"Argo CD\\nauto-sync, self-heal\"]; "
    "api [label=\"Kubernetes API\"]; dep [label=\"Deployment\"]; rs [label=\"ReplicaSet\"]; "
    "pod [label=\"Pod\"]; svc [label=\"Service\"]; "
    "git -> argo [label=\" HTTPS\"]; argo -> api; api -> dep; dep -> rs; rs -> pod; "
    "svc -> pod [label=\" selector\"] }",
    caption="Контур GitOps стенда",
)
r.text(
    f"Желаемое состояние хранится в Git, Argo CD забирает его и приводит "
    f"к нему кластер, схема контура дана {r.ref.on_figure(d_scheme)}."
)
for para in TASK2_TEXT:
    r.text(para)
f04 = r.figure(FIG / "pr15-04-argocd.png", "Компоненты Argo CD и статусы приложения")
r.text(f"Готовность компонентов, доступность интерфейса и дерево ресурсов видны {r.ref.on_figure(f04)}.")
lst_app = r.listing(
    (BASE / "devops-gitops" / "argocd" / "application.yml").read_text(encoding="utf-8"),
    "Манифест Application demo-web",
)
r.text(f"Источник, ветка, путь и политика синхронизации заданы {r.ref.on_listing(lst_app)}.")
r.text("Application зафиксирован коммитом d1d8e8f и отправлен в main.")

r.h1("4 Задание 3. Автоматическое обновление из Git")
r.task("Задание 3. Выпустить версию 1.1.0 только изменением в Git.")
r.text(
    "Перед правкой зафиксированы ReplicaSet demo-web-565464748f и два Pod, "
    "в манифесте поменяно только значение APP_VERSION с 1.0.0 на 1.1.0. "
    "Коммит a850386 отправлен в main, кнопка Sync не нажималась."
)
for para in TASK3_TEXT:
    r.text(para)
f05 = r.figure(FIG / "pr15-05-sync110.png", "Автосинхронизация версии 1.1.0")
r.text(f"Смена ревизии, новые Pod и ответ 1.1.0 зафиксированы {r.ref.on_figure(f05)}.")

r.h1("5 Задание 4. Дрейф и self-heal")
r.task("Задание 4. Внести ручное расхождение и дождаться самовосстановления.")
for para in TASK4_TEXT:
    r.text(para)
f06 = r.figure(FIG / "pr15-06-heal.png", "Ручное масштабирование и возврат 2/2")
r.text(f"Вывод scale, наблюдение и неизменный коммит показаны {r.ref.on_figure(f06)}.")

r.h1("6 Самостоятельная работа. Несуществующий тег образа")
r.task("Самостоятельная работа. Диагностировать ошибочный тег и откатить через Git.")
for para in SELF_TEXT:
    r.text(para)
f07 = r.figure(FIG / "pr15-07-badtag.png", "Ошибочный тег, события Pod и откат")
r.text(f"События ErrImagePull, статус при инциденте и коммит отката видны {r.ref.on_figure(f07)}.")

r.h1("7 Факультативное задание. Самовосстановление Pod")
r.task("Факультативное задание. Удалить готовый Pod без изменения Deployment.")
for para in EXTRA_TEXT:
    r.text(para)
f08 = r.figure(FIG / "pr15-08-poddel.png", "Удаление Pod и поднятая замена")
r.text(f"Удалённый Pod и его замена в статусе Running показаны {r.ref.on_figure(f08)}.")

r.h1("Ответы на контрольные вопросы")
r.numbered(QUESTIONS_TEXT)

r.h1("Заключение", center=True)
r.numbered(CONCLUSION_TEXT)

for key, kw in [
    ("k3d", dict(type="web", authors=["k3d"], title="k3d. Overview",
                 url="https://k3d.io/stable/", accessed="30.11.2026", year=2026)),
    ("k3dcreate", dict(type="web", authors=["k3d"], title="k3d. Cluster create",
                 url="https://k3d.io/stable/usage/commands/k3d_cluster_create/",
                 accessed="30.11.2026", year=2026)),
    ("k3dimport", dict(type="web", authors=["k3d"], title="k3d. Image import",
                 url="https://k3d.io/stable/usage/commands/k3d_image_import/",
                 accessed="30.11.2026", year=2026)),
    ("kubetools", dict(type="web", authors=["Kubernetes"], title="Kubernetes. Install Tools",
                 url="https://kubernetes.io/docs/tasks/tools/",
                 accessed="30.11.2026", year=2026)),
    ("deployments", dict(type="web", authors=["Kubernetes"], title="Kubernetes. Deployments",
                 url="https://kubernetes.io/docs/concepts/workloads/controllers/deployment/",
                 accessed="30.11.2026", year=2026)),
    ("service", dict(type="web", authors=["Kubernetes"], title="Kubernetes. Service",
                 url="https://kubernetes.io/docs/concepts/services-networking/service/",
                 accessed="30.11.2026", year=2026)),
    ("portforward", dict(type="web", authors=["Kubernetes"], title="Kubernetes. kubectl port-forward",
                 url="https://kubernetes.io/docs/reference/kubectl/generated/kubectl_port-forward/",
                 accessed="30.11.2026", year=2026)),
    ("argostart", dict(type="web", authors=["Argo CD"], title="Argo CD. Getting Started",
                 url="https://argo-cd.readthedocs.io/en/stable/getting_started/",
                 accessed="30.11.2026", year=2026)),
    ("autosync", dict(type="web", authors=["Argo CD"], title="Argo CD. Automated Sync Policy",
                 url="https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/",
                 accessed="30.11.2026", year=2026)),
    ("argorel", dict(type="web", authors=["Argo CD"], title="Argo CD. Release v3.6.1",
                 url="https://github.com/argoproj/argo-cd/releases/tag/v3.6.1",
                 accessed="30.11.2026", year=2026)),
    ("nginximg", dict(type="web", authors=["Nginx"], title="Nginx. Official Image",
                 url="https://hub.docker.com/_/nginx", accessed="30.11.2026", year=2026)),
    ("argoinstall", dict(type="web", authors=["Argo CD"],
                 title="Argo CD. Installation: tested Kubernetes versions",
                 url="https://argo-cd.readthedocs.io/en/stable/operator-manual/installation/",
                 accessed="30.11.2026", year=2026)),
    ("k3srel", dict(type="web", authors=["K3s"], title="K3s. Release notes v1.35.X",
                 url="https://docs.k3s.io/release-notes/v1.35.X",
                 accessed="30.11.2026", year=2026)),
    ("kubeconfig", dict(type="web", authors=["k3d"], title="k3d. Handling Kubeconfigs",
                 url="https://k3d.io/stable/usage/kubeconfig/",
                 accessed="30.11.2026", year=2026)),
    ("k3sreq", dict(type="web", authors=["K3s"], title="K3s. Requirements",
                 url="https://docs.k3s.io/installation/requirements",
                 accessed="30.11.2026", year=2026)),
]:
    r.bib.add(key, **kw)

r.text(f"Установка k3d описана в источнике {r.bib.cite('k3d')}, создание кластера {r.bib.cite('k3dcreate')}.")
r.text(f"Работа kubectl и манифесты опираются на {r.bib.cite('kubetools')}, {r.bib.cite('deployments')}, {r.bib.cite('service')}.")
r.text(f"Проброс портов выполнен по {r.bib.cite('portforward')}, образ взят из {r.bib.cite('nginximg')}.")
r.text(f"Установка и синхронизация Argo CD следуют {r.bib.cite('argostart')}, {r.bib.cite('autosync')}, релиз {r.bib.cite('argorel')}.")
r.text(f"Требования и версии сверены с {r.bib.cite('argoinstall')}, {r.bib.cite('k3srel')}, {r.bib.cite('k3sreq')}, {r.bib.cite('kubeconfig')}, {r.bib.cite('k3dimport')}.")
r.bib.references()

r.h1("Соответствие условиям перед сдачей", center=True)
t_final = r.table(TABLE6_ROWS, "Проверка условий таблицы 6 методички")
r.text(f"Каждое условие таблицы 6 закрыто фактом из работы {r.ref.in_table(t_final)}.")

r.h1("Примечание о стенде", center=True)
r.text(
    "Кластер общий для машины: параллельно в нём видны чужой Application "
    "exam-web с namespace devops16 и пробросы monitoring16, мои объекты "
    "лежат строго в devops-demo и argocd. В середине работы компоненты Argo CD "
    "перезапустились, из-за этого обнаружение коммита 1.1.0 заняло около "
    "трёх с половиной минут вместо трёх, на результат это не повлияло."
)
r.text(
    "Три вынужденных отступления задокументированы выше: импорт образа "
    "напрямую через ctr, однострочный printf и проброс на порту 18080. "
    "Пароль admin использован только для входа в локальный интерфейс "
    "и нигде не сохранён."
)

r.save(BASE / "docs" / "report.docx")
