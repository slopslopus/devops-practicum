# -*- coding: utf-8 -*-
"""Отчёт по контрольной работе № 4. Terraform + Argo CD + Prometheus + Grafana."""
import sys
from pathlib import Path

sys.path.insert(0, "/Users/d.d.lyapunov/.omp/agent/skills/gost-report/scripts")
sys.path.insert(0, "/Users/d.d.lyapunov/GolandProjects/MIREA/5c/devops")

from devops_title import DevopsReport, devops_title  # noqa: E402
import gost_report as _gr  # noqa: E402

_gr._TITLE_TOP_GAP = 2
_gr._TITLE_MID_GAP = 5

BASE = Path(__file__).resolve().parent.parent
FIG = BASE / "docs" / "figures"

r = DevopsReport(
    devops_title(
        work_type="Контрольная работа",
        work_number="№4",
        topic="Инфраструктура как код, GitOps и наблюдаемость. Terraform, Argo CD, Prometheus и Grafana",
        student_name="Ляпунов Д.Д.",
        student_group="ЭФБО-04-24",
        teacher_name="Гиматдинов Д.М.",
        teacher_label="Преподаватель",
        year="2026",
        discipline="Инструменты девопс",
        department="Кафедра индустриального программирования",
    )
)

r.bib.add("tfplan", type="web", authors=["HashiCorp"],
          title="Terraform. plan",
          url="https://developer.hashicorp.com/terraform/cli/commands/plan",
          accessed="06.12.2026")
r.bib.add("ghprov", type="web", authors=["GitHub Provider Maintainers"],
          title="GitHub Provider 6.7.2",
          url="https://registry.terraform.io/providers/integrations/github/6.7.2/docs",
          accessed="06.12.2026")
r.bib.add("argosync", type="web", authors=["Argo Project Authors"],
          title="Argo CD. Automated Sync Policy",
          url="https://argo-cd.readthedocs.io/en/stable/user-guide/auto_sync/",
          accessed="06.12.2026")
r.bib.add("k8smetrics", type="web", authors=["Kubernetes Authors"],
          title="Kubernetes. Metrics Reference",
          url="https://v1-35.docs.kubernetes.io/docs/reference/instrumentation/metrics/",
          accessed="06.12.2026")
r.bib.add("kubeletauth", type="web", authors=["Kubernetes Authors"],
          title="Kubernetes. Kubelet authentication/authorization",
          url="https://kubernetes.io/docs/reference/access-authn-authz/kubelet-authn-authz/",
          accessed="06.12.2026")
r.bib.add("promcfg", type="web", authors=["Prometheus Authors"],
          title="Prometheus. Configuration",
          url="https://prometheus.io/docs/prometheus/latest/configuration/configuration/",
          accessed="06.12.2026")
r.bib.add("grafprov", type="web", authors=["Grafana Labs Team"],
          title="Grafana. Provision Grafana",
          url="https://grafana.com/docs/grafana/latest/administration/provisioning/",
          accessed="06.12.2026")

r.toc_static([
    (1, "Введение", 3),
    (1, "1 Репозиторий средствами Terraform", 4),
    (1, "2 GitOps деплой через Argo CD", 7),
    (1, "3 Мониторинг и выпуск новой версии", 9),
    (1, "4 Ответы на вопросы к защите", 15),
    (1, "Заключение", 16),
    (1, "Список использованных источников", 17),
])

r.h1("Введение", center=True)
r.text(
    "Цель работы: показать полный цикл GitOps по методичке контрольной работы "
    f"№ 4 {r.bib.cite('tfplan', 'ghprov', 'argosync')}: репозиторий создаётся кодом "
    "Terraform, приложение в кластере k3d ведёт Argo CD с auto-sync и self-heal, "
    "метрики собирают Prometheus и Grafana, а выпуск новой версии идёт только "
    "через коммит в Git.")
r.text(
    "Стенд: macOS arm64, кластер k3d-devops15 из одного узла, созданный в ПР № 15 "
    "и переиспользованный здесь (узел k3d-devops15-server-0, Kubernetes выпуска 1.35.9, "
    "сборка k3s1, статус Ready), Terraform выпуска 1.13.5, провайдер "
    "integrations/github 6.8.0, Argo CD выпуска 3.6.1, Prometheus v3.13.5, "
    "Grafana 13.2.4-ubuntu, учебный сервис demo-web собственной сборки. "
    "Портфорварды подняты на портах 19090 и 13000 после ретраев, "
    "базовые порты 9090 и 3000 на общей машине уже заняты чужими процессами.")
r.text(
    "Отклонения от методички зафиксированы по тексту и не меняют проверяемых "
    "механизмов: провайдер 6.8.0 вместо 6.7.2 (в версии 6.7.2 дефект схемы, "
    "лог tf672-validate-fail.log), мониторинг собран по тексту §2.2 "
    "(приложенный файл в поставке отсутствует), образ demo-web собран "
    "взамен артефакта ПР № 15 с тем же контрактом (эндпоинт версии, пробы, лимиты).")

r.h1("1 Репозиторий средствами Terraform")
r.task("Задание 1. Создать репозиторий кодом Terraform, показать план и state, найти и устранить дрейф.")
r.text(
    "Каталог terraform-github-exam содержит только providers.tf, variables.tf "
    "с объявлением github_owner, .gitignore и terraform.tfvars со значением "
    "slopslopus. Состояние, планы и main.tf из прошлых работ не копировались. "
    "Перед работой задан umask 077, токен подан через переменную окружения "
    "GITHUB_TOKEN и нигде не записан.")
l_prov = r.listing(
    'terraform {\n'
    '  required_version = ">= 1.5.0"\n'
    '  required_providers {\n'
    '    github = {\n'
    '      source  = "integrations/github"\n'
    '      version = "6.8.0"\n'
    '    }\n'
    '  }\n'
    '}\n'
    'provider "github" {\n'
    '  owner = var.github_owner\n'
    '}',
    "Файл providers.tf")
r.text(
    f"Версия 6.8.0 в листинге {l_prov} отличается от методички 6.7.2 вынужденно. "
    "Провайдер 6.7.2 не проходит внутреннюю проверку схемы ни на одном ядре "
    "(Terraform 1.13.5, 1.9.8, 1.5.7 и OpenTofu 1.13.11, ошибка "
    "github_actions_secret: No Update defined, must set ForceNew on "
    "destroy_on_drift, лог tf672-validate-fail.log). Блокировка 6.8.0 "
    "зафиксирована в .terraform.lock.hcl, проверка terraform validate чистая. "
    "Нижняя граница 1.5.0 в листинге взята из методички контрольной № 4, "
    "в ПР № 13 граница была 1.6.0, рабочее ядро 1.13.5 удовлетворяет обеим.")
l_main = r.listing(
    'resource "github_repository" "lab" {\n'
    '  name        = "devops-gitops-exam"\n'
    '  description = "Managed by Terraform"\n'
    '  visibility  = "public"\n'
    '  auto_init          = true\n'
    '  gitignore_template = "Terraform"\n'
    '  has_issues = true\n'
    '}',
    "Файл main.tf")
r.text(
    f"Ресурс в листинге {l_main} задаёт имя devops-gitops-exam, описание "
    "Managed by Terraform, публичную видимость, начальный коммит с README "
    "в ветке main и включённые Issues. Описание методики "
    f"приведено в документации провайдера {r.bib.cite('ghprov')}, команда плана "
    f"в документации Terraform {r.bib.cite('tfplan')}.")
f1 = r.figure(FIG / "pr16-01-tf-plan-apply.png", "План, применение и state создания репозитория")
r.text(
    f"Первый план даёт 1 to add, применение создаёт ресурс за 10 секунд, "
    f"команда state list показывает github_repository.lab, повторный план "
    f"расхождений не находит {r.ref.on_figure(f1)}. Репозиторий доступен по адресу "
    "https://github.com/slopslopus/devops-gitops-exam.")
r.text(
    "Дрейф внесён вручную через интерфейс GitHub: описание заменено на "
    "Manual change без правки HCL. План с флагом -detailed-exitcode даёт "
    "1 to change и код возврата 2, применение возвращает описание "
    "Managed by Terraform, следующий план даёт код 0. State не удалялся, "
    "при неожиданном действии план не применялся бы.")
f2 = r.figure(FIG / "pr16-02-tf-drift-heal.png", "Дрейф описания: код 2, восстановление, код 0")
r.text(
    f"Коды 2 и 0 и оба плана видны {r.ref.on_figure(f2)}. Код 0 означает "
    "отсутствие изменений, код 2 означает найденные изменения, код 1 "
    "означал бы ошибку.")

r.h1("2 GitOps деплой через Argo CD")
r.task("Задание 2. Опубликовать манифесты в Git, дать Argo CD самому собрать Deployment и Service, проверить реплику и HTTP ответ.")
r.text(
    "Репозиторий склонирован, автор настроен на адрес noreply. Из прошлой работы "
    "перенесены только k8s/deployment.yml, k8s/service.yml и "
    "argocd/application.yml с сохранением каталогов, HCL и state не копировались. "
    "В Deployment заданы replicas 1 и APP_VERSION 1.0.0, имя demo-web, контейнер "
    "web, пробы liveness и readiness на корень, лимиты 500m и 128Mi. Service "
    "без изменений. В Application заданы имя exam-web, repoURL нового "
    "репозитория, ветка main, путь k8s, назначение devops16, auto-sync "
    f"с self-heal и prune false {r.bib.cite('argosync')}.")
l_dep = r.listing(
    "replicas: 1\n"
    "image: demo-web:1.0.0\n"
    "env: APP_VERSION=1.0.0\n"
    "syncPolicy: automated {prune: false, selfHeal: true}",
    "Ключевые поля Deployment и Application")
r.text(
    f"Связка в листинге {l_dep} сокращена до проверяемых полей, полные файлы "
    "лежат в каталогах k8s и argocd работы. Прямой push в main разрешён, "
    "коммит a0da25d11f1721a99dc266c5cc16285afef6b4d8.")
r.text(
    "Namespace devops16 создан, проверка dry-run прошла, применён только "
    "Application. Deployment и Service руками не применялись, их собрал "
    "Argo CD из Git. Приложение exam-web перешло в Synced и Healthy "
    "на ревизии a0da25d за время первого ожидания.")
f3 = r.figure(FIG / "pr16-03-argocd-sync1.png", "Synced и Healthy, реплика 1/1, ответ version 1.0.0")
r.text(
    f"Вывод deploy, rs, pods и svc даёт 1/1, exec в Pod возвращает "
    f"версию 1.0.0, имя Pod demo-web-5fcb9d998f-nkwnd {r.ref.on_figure(f3)}. "
    "Метрики приложения появятся в Prometheus после минуты сбора, "
    "в это время настраивались панели.")

r.h1("3 Мониторинг и выпуск новой версии")
r.task("Задание 3. Поднять Prometheus и Grafana, собрать две панели, выпустить версию через Git, показать self-heal.")
r.h2("3.1 Стек мониторинга и панели")
r.text(
    "Стек поднят в namespace monitoring16 из манифеста monitoring "
    "DEV_16_monitoring.yml: Deployment и Service Prometheus и Grafana, "
    "ConfigMap с prometheus.yml, ServiceAccount с ClusterRole на nodes/proxy. "
    "Формат файла описан в документации Prometheus "
    f"{r.bib.cite('promcfg')}. Сбор идёт с kubelet через API Kubernetes "
    "с проверкой TLS и токеном, путь metrics/resource узла k3d-devops15-server-0. "
    "Оставлен только нужный набор метрик контейнера web через "
    "metric_relabel_configs. Хранилище emptyDir.")
r.text(
    "Первая подача конфига не стартовала: в Prometheus 3 ключ "
    "metric_relabelings переименован в metric_relabel_configs, лог "
    "prom-crash.log. После правки оба Deployment в статусе Rolled out. "
    "Промисточник в Grafana заведён провижинингом "
    f"{r.bib.cite('grafprov')}, пароль admin сменён при первом входе. "
    "Состав рядов сверен со справочником метрик Kubernetes "
    f"{r.bib.cite('k8smetrics')}, доступ к ним идёт через проверку "
    f"подлинности kubelet {r.bib.cite('kubeletauth')}.")
f4 = r.figure(FIG / "pr16-04-prom-targets.png", "Страница Targets, job kubelet в статусе UP")
r.text(
    f"Страница Targets показывает job kubelet со статусом UP, запрос "
    f"up по этому job возвращает 1 {r.ref.on_figure(f4)}. Метрик приложения "
    "до деплоя нет, это ожидаемо.")
l_cpu = r.listing(
    'sum by (pod) (rate(container_cpu_usage_seconds_total'
    '{job="kubelet", namespace="devops16", container="web"}[1m])) * 100',
    "Запрос панели CPU, единица Percent 0-100")
l_ram = r.listing(
    'sum by (pod) (container_memory_working_set_bytes'
    '{job="kubelet", namespace="devops16", container="web"}) / 1024 / 1024',
    "Запрос панели RAM, единица МиБ")
r.text(
    f"Дашборд DevOps exam содержит две панели Time series. Запрос CPU "
    f"в листинге {l_cpu} берёт rate за минуту и умножает на 100, запрос RAM "
    f"в листинге {l_ram} делит байты на 1024 в квадрате. В обоих фильтр по "
    "job, namespace и container, группировка суммированием по Pod, легенда "
    "{{pod}}. Дашборд заведён скриптом work/mkdash.py с диапазоном 15 минут "
    "и обновлением 15 секунд. Единица CPU Percent, единица RAM МиБ.")
f5 = r.figure(FIG / "pr16-05-grafana-before.png", "Ответы PromQL по памяти и CPU, архивная серия nkwnd и живая проверка")
r.text(
    f"Кадр панелей за период исходной ревизии сохранить не удалось: хранилище "
    f"Prometheus emptyDir и база Grafana сброшены рестартом стенда в день сдачи. "
    f"Вместо кадра {r.ref.on_figure(f5)} показывает ответы тех же запросов: "
    "архивную строку памяти исходного Pod nkwnd 11386880 байт из лога "
    "prom-series-v2.log и живую проверку по текущим Pod. Загрузка CPU "
    "близка к нулю, это допустимо.")
r.h2("3.2 Выпуск версии 1.2.0 через Git")
r.text(
    "В Git изменены только два параметра Deployment: версия 1.2.0-lyapunov "
    "и число реплик 2. Кнопка Sync не нажималась. Коммит "
    "5749e108e085c85b2ad89dc8b84789e2e35554a1 отправлен, SHA записан "
    "командой rev-parse.")
f6 = r.figure(FIG / "pr16-06-argocd-sync2.png", "Новая ревизия Synced, два Pod, ответ version 1.2.0-lyapunov")
r.text(
    f"Автодетект занял около четырёх минут. Application показывает Synced и "
    f"Healthy на новой ревизии, rollout завершён, два новых Pod "
    f"demo-web-d84c47977-27z6n и demo-web-d84c47977-m9z5q в статусе Running, "
    f"ответ с версией 1.2.0-lyapunov, имя Service сохранилось {r.ref.on_figure(f6)}.")
r.text(
    "После рестарта стенда Pod получили новые имена в том же ReplicaSet "
    "d84c47977, в кадре живые серии demo-web-d84c47977-drxvm и "
    "demo-web-d84c47977-f8zr8, исторического участка в хранилище нет. "
    "CPU вдвое не вырос, нагрузка учебная.")
f7 = r.figure(FIG / "pr16-07-grafana-after.png", "Панели после релиза, живые серии Pod d84c47977")
r.text(
    f"Соответствие имён на графиках выводу kubectl проверено {r.ref.on_figure(f7)}.")
r.h2("3.3 Самовосстановление")
r.text(
    "Без изменения Git выполнено ручное масштабирование до одной реплики. "
    "Sync не нажимался, масштабирование назад не выполнялось.")
f8 = r.figure(FIG / "pr16-08-selfheal.png", "Ручное сужение до одной реплики и возврат 2/2")
r.text(
    f"Argo CD вернул 2/2 средствами self-heal, SHA в Git и в Application "
    f"остался прежним 5749e10 {r.ref.on_figure(f8)}. Ручное состояние "
    "отменилось, потому что желаемое состояние задаёт Git, а self-heal "
    "непрерывно сверяет кластер с ним.")

r.h1("4 Ответы на вопросы к защите")
r.numbered([
    "State хранит привязку ресурсов к конфигурации. Код 0 означает отсутствие изменений, код 1 означает ошибку, код 2 означает найденные изменения.",
    "Описание прочиталось из API при refresh, HCL не менялся. Коммит фиксирует только текст файлов, а state хранит последнее известное состояние инфраструктуры.",
    "Terraform apply меняет мир по вызову человека. Автосинхронизация Argo CD непрерывно сверяет кластер с Git и подтягивает изменения без команды.",
    "Auto-sync подтягивает изменения из Git, self-heal отменяет ручные правки в кластере. Масштабирование до одной реплики разошлось с Git и было отменено.",
    "Deployment создал новый ReplicaSet, старые Pod ушли. Service выбирает Pod по метке app, поэтому имя и адрес сохранились.",
    "Synced означает совпадение с Git, Healthy означает готовность ресурсов. При ImagePullBackOff образ не тянется, но манифесты совпадают, поэтому Synced возможен при неготовности.",
    "CPU счётчик, скорость видна только через rate. RAM измеритель, значение читается напрямую. 100 процентов означает полное одно ядро в панели.",
    f"Метрика up означает успешный scrape цели, параметры сбора заданы в конфигурации {r.bib.cite('promcfg')}. Она не говорит о наличии нужных рядов и о доступности HTTP сервиса.",
    f"Метрики VM сняты с другой машины и другого job. Для кластера k3d нужен опрос kubelet узла k3d-devops15-server-0, доступ описан в разделе проверки подлинности {r.bib.cite('kubeletauth')}.",
    "Фильтр namespace отсекает чужие Pod, группировка по Pod разделяет реплики и сохраняет историю каждой серии.",
])

r.h1("Заключение", center=True)
r.numbered([
    "Репозиторий devops-gitops-exam создан кодом Terraform, дрейф найден кодом 2 и устранён с возвратом кода 0.",
    "Argo CD собрал Deployment и Service из Git, приложение exam-web показало Synced и Healthy на обеих ревизиях.",
    "Панели CPU и RAM собраны по правилам методички, релиз 1.2.0-lyapunov вышел только через Git, self-heal вернул 2/2 после ручного сужения.",
])

TIMES_ROWS = [
    ["Этап", "План, мин", "Факт, мин"],
    ["Проверка допуска", "5", "6"],
    ["Задание 1. Репозиторий средствами Terraform", "10", "22"],
    ["Задание 2. GitOps деплой", "10", "16"],
    ["Задание 3. Мониторинг и выпуск новой версии", "15", "38"],
    ["Итоговый контроль, резерв", "5", "8"],
    ["Итого", "45", "90"],
]
t_times = r.table(TIMES_ROWS, "План и факт по этапам, минуты")
r.text(
    f"Перерасход в таблице {t_times} дали три разбора: дефект схемы провайдера "
    "6.7.2, конфликт локальных портов с чужими процессами и сброс базы Grafana "
    "при рестарте пода. Проверяемая механика от этого не меняется.")

REV_ROWS = [
    ["Версия", "SHA", "Реплики", "HTTP ответ"],
    ["1.0.0", "a0da25d", "1", "version=1.0.0"],
    ["1.2.0-lyapunov", "5749e10", "2", "version=1.2.0-lyapunov"],
]
t_rev = r.table(REV_ROWS, "Ревизии приложения exam-web")
r.text(
    f"Обе ревизии в таблице {t_rev} прошли полный путь Git, Argo CD, Pod, Grafana.")

r.bib.references()

from docx.enum.text import WD_ALIGN_PARAGRAPH as _WDAP  # noqa: E402
for _p in r.doc.paragraphs:
    if _p.style.name == "Heading 1" and "ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ" in _p.text.upper():
        for _run in _p.runs:
            _run.font.bold = True


def _fix_second_section_titlepg(doc):
    from docx.oxml.ns import qn as _qn
    for s in doc.sections[1:]:
        tp = s._sectPr.find(_qn("w:titlePg"))
        if tp is not None:
            s._sectPr.remove(tp)


def _fix_caption_styles(doc):
    from docx.enum.text import WD_ALIGN_PARAGRAPH as _WDA
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("Рисунок ") and " — " in t:
            p.alignment = _WDA.CENTER
            for run in p.runs:
                run.font.bold = False
                run.font.italic = True
        elif t.startswith("Таблица ") and " — " in t:
            p.alignment = _WDA.JUSTIFY


_fix_second_section_titlepg(r.doc)
_fix_caption_styles(r.doc)
r.doc.core_properties.title = "Контрольная работа №4. Terraform, Argo CD, Prometheus и Grafana"
r.doc.core_properties.author = "Ляпунов Д.Д."
r.doc.core_properties.subject = "Инструменты девопс"

out = r.save(BASE / "docs" / "report.docx")
print(f"Wrote {out}")
