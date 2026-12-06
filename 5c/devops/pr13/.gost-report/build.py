# -*- coding: utf-8 -*-
"""Отчёт по практической работе № 13. Terraform и GitHub."""
import sys
from pathlib import Path

sys.path.insert(0, "/Users/d.d.lyapunov/.omp/agent/skills/gost-report/scripts")
sys.path.insert(0, "/Users/d.d.lyapunov/GolandProjects/MIREA/5c/devops")
sys.path.insert(0, str(Path(__file__).resolve().parent))

from report_text import (  # noqa: E402
    CODES_ROWS,
    CONCLUSION_TEXT,
    INTRO_TEXT,
    PROT_ROWS,
    Q_TEXT,
    READY_ROWS,
    READY_TEXT,
    REPORT_META,
    RES_ROWS,
    SELF_TEXT,
    STAND_TEXT,
    T6_ROWS,
    TASK1_TEXT,
    TASK2_TEXT,
    TASK3_TEXT,
    TASK4_TEXT,
)

from devops_title import DevopsReport, devops_title  # noqa: E402
import gost_report as _gr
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
        (1, "1 Готовность к работе", 4),
        (1, "2 Проект и создание репозитория", 6),
        (1, "3 Защита ветки и коллаборатор", 10),
        (1, "4 Webhook и доставка событий", 13),
        (1, "5 Дрейф конфигурации и восстановление", 15),
        (1, "6 Самостоятельная работа", 17),
        (1, "7 Ответы на контрольные вопросы", 19),
        (1, "Заключение", 21),
        (1, "Список использованных источников", 22),
        (1, "Соответствие условиям перед сдачей", 24),
        (1, "Примечание о стенде", 25),
    ]
)
r.bib.add("tf-install", type="web", authors=["HashiCorp"],
          title="Install Terraform",
          url="https://developer.hashicorp.com/terraform/install",
          accessed="06.12.2026")
r.bib.add("plan-ref", type="web", authors=["HashiCorp"],
          title="Terraform plan command reference",
          url="https://developer.hashicorp.com/terraform/cli/commands/plan",
          accessed="06.12.2026")
r.bib.add("sensitive-data", type="web", authors=["HashiCorp"],
          title="Manage sensitive data in your configuration",
          url="https://developer.hashicorp.com/terraform/language/manage-sensitive-data",
          accessed="06.12.2026")
r.bib.add("gh-provider", type="web", authors=["Integrations"],
          title="GitHub Provider",
          url="https://registry.terraform.io/providers/integrations/github/6.8.0/docs",
          accessed="06.12.2026")
r.bib.add("repo-resource", type="web", authors=["Integrations"],
          title="Resource: github_repository",
          url="https://registry.terraform.io/providers/integrations/github/6.8.0/docs/resources/repository",
          accessed="06.12.2026")
r.bib.add("branch-protection", type="web", authors=["Integrations"],
          title="Resource: github_branch_protection",
          url="https://registry.terraform.io/providers/integrations/github/6.8.0/docs/resources/branch_protection",
          accessed="06.12.2026")
r.bib.add("collaborator-resource", type="web", authors=["Integrations"],
          title="Resource: github_repository_collaborator",
          url="https://registry.terraform.io/providers/integrations/github/6.8.0/docs"
              "/resources/repository_collaborator",
          accessed="06.12.2026")
r.bib.add("webhook-resource", type="web", authors=["Integrations"],
          title="Resource: github_repository_webhook",
          url="https://registry.terraform.io/providers/integrations/github/6.8.0/docs"
              "/resources/repository_webhook",
          accessed="06.12.2026")
r.bib.add("gh-scopes", type="web", authors=["GitHub"],
          title="Scopes for OAuth apps",
          url="https://docs.github.com/en/apps/oauth-apps/building-oauth-apps/scopes-for-oauth-apps",
          accessed="06.12.2026")
r.bib.add("testing-webhooks", type="web", authors=["GitHub"],
          title="Testing webhooks",
          url="https://docs.github.com/en/webhooks/testing-and-troubleshooting-webhooks/testing-webhooks",
          accessed="06.12.2026")
r.bib.add("webhook-422", type="web", authors=["Integrations"],
          title="Creation of github_repository fails from v6.7.0 onwards, issue 2988",
          url="https://github.com/integrations/terraform-provider-github/issues/2988",
          accessed="06.12.2026")
r.bib.add("email-addresses", type="web", authors=["GitHub"],
          title="Email addresses",
          url="https://docs.github.com/en/account-and-profile/concepts/email-addresses",
          accessed="06.12.2026")
r.bib.add("viewing-deliveries", type="web", authors=["GitHub"],
          title="Viewing webhook deliveries",
          url="https://docs.github.com/en/webhooks/testing-and-troubleshooting-webhooks/viewing-webhook-deliveries",
          accessed="06.12.2026")
r.bib.add("redelivering-webhooks", type="web", authors=["GitHub"],
          title="Redelivering webhooks",
          url="https://docs.github.com/en/webhooks/testing-and-troubleshooting-webhooks/redelivering-webhooks",
          accessed="06.12.2026")

r.h1("Введение", center=True)
for para in INTRO_TEXT:
    r.text(para)

r.h1("1 Готовность к работе")
r.task("Задание 0. Проверка готовности по Таблице 3 методички.")
t_ready = r.table(READY_ROWS, "Условия готовности и их подтверждение")
for para in READY_TEXT:
    r.text(para)
r.text(
    f"Дистрибутив беру с официальной страницы установки: версия 1.13.5 покрывает "
    f"требование методички от 1.6 {r.bib.cite('tf-install')}. "
    f"Области public_repo хватает на учебные операции с репозиторием, "
    f"полный доступ не нужен {r.bib.cite('gh-scopes')}."
)
f01 = r.figure(FIG / "pr13-01-readiness.png", "Готовность: версия, владелец, SSH")
r.text(
    f"Версия, login и результат проверки SSH видны {r.ref.on_figure(f01)}, "
    f"таблица выше сводит все семь условий {r.ref.in_table(t_ready)}."
)
r.h1("2 Проект и создание репозитория")
r.task("Задание 1. Проект, первый план и создание репозитория.")
for para in TASK1_TEXT:
    r.text(para)
lst_prov = r.listing(
    (BASE / "terraform-github" / "providers.tf").read_text(encoding="utf-8"),
    "Провайдер и его версия",
)
r.text(
    f"Провайдер выполняет запросы к API GitHub, версию фиксирую жёстко "
    f"{r.bib.cite('gh-provider')}, детали отклонения в примечании о стенде, "
    f"блок целиком показан {r.ref.on_listing(lst_prov)}."
)
lst_vars = r.listing(
    (BASE / "terraform-github" / "variables.tf").read_text(encoding="utf-8"),
    "Переменные проекта",
)
lst_repo = r.listing(
    'resource "github_repository" "lab" {\n'
    '  name        = "devops-terraform-lab"\n'
    '  description = "Managed by Terraform"\n'
    '  visibility  = "public"\n'
    '  auto_init   = true\n'
    '  has_issues  = true\n'
    "}",
    "Ресурс репозитория",
)
r.text(
    f"Переменные без секретов перечислены {r.ref.on_listing(lst_vars)}, "
    f"репозиторий описан {r.ref.on_listing(lst_repo)}: auto_init создаёт "
    f"репозиторий коммитом с README {r.bib.cite('repo-resource')}."
)
t_res = r.table(RES_ROWS, "Ресурсы проекта и их назначение")
f02 = r.figure(FIG / "pr13-02-plan1.png", "Первый план: одно добавление")
r.text(
    f"План даёт 1 добавить, 0 изменить, 0 удалить, ресурсы перечислены "
    f"{r.ref.in_table(t_res)}, хвост плана показан {r.ref.on_figure(f02)}."
)
f03 = r.figure(FIG / "pr13-03-apply1.png", "Применение и состояние репозитория")
r.text(
    f"Apply добавляет один объект, state хранит один адрес, output печатает "
    f"URL, всё это видно {r.ref.on_figure(f03)}."
)
f10 = r.figure(FIG / "pr13-10-repo.png", "Репозиторий devops-terraform-lab на GitHub")
r.text(
    f"Страница репозитория на GitHub подтверждает, что репозиторий действительно "
    f"создан {r.ref.on_figure(f10)}."
)

r.h1("3 Защита ветки и коллаборатор")
r.task("Задание 2. Правило main, приглашение, блокировка PR.")
for para in TASK2_TEXT:
    r.text(para)
lst_prot = r.listing(
    'resource "github_branch_protection" "main" {\n'
    '  repository_id  = github_repository.lab.node_id\n'
    '  pattern        = "main"\n'
    "  enforce_admins = true\n"
    "\n"
    "  required_pull_request_reviews {\n"
    "    required_approving_review_count = 1\n"
    "    dismiss_stale_reviews           = true\n"
    "  }\n"
    "}\n"
    "\n"
    'resource "github_repository_collaborator" "reviewer" {\n'
    "  repository = github_repository.lab.name\n"
    '  username   = var.collaborator_login\n'
    '  permission = "push"\n'
    "}",
    "Защита ветки и коллаборатор",
)
r.text(
    f"Оба блока показаны {r.ref.on_listing(lst_prot)}: сброс одобрений при новых "
    f"коммитах следует из документации правила {r.bib.cite('branch-protection')}, "
    f"право push даёт запись в учебный репозиторий "
    f"{r.bib.cite('collaborator-resource')}."
)
t_prot = r.table(PROT_ROWS, "Параметры правила защиты main")
f04 = r.figure(FIG / "pr13-04-task2.png", "Второй план, применение, приглашение")
r.text(
    f"План второго шага добавляет два объекта, параметры правила сведены "
    f"{r.ref.in_table(t_prot)}, применение и ожидание приглашения видны "
    f"{r.ref.on_figure(f04)}."
)
f11 = r.figure(FIG / "pr13-11-pr.png", "PR 1: открыт, два коммита, ревью нет")
r.text(
    f"PR 1 открыт из test/protection в main, два коммита на месте, ревью нет, "
    f"слияние ждёт одобрения по правилу. Блокировку подтверждает API: BLOCKED "
    f"и REVIEW_REQUIRED в логе 18_pr_blocked.txt {r.ref.on_figure(f11)}."
)
r.h1("4 Webhook и доставка событий")
r.task("Задание 3. Канал, создание webhook, журнал доставок.")
for para in TASK3_TEXT:
    r.text(para)
lst_hook = r.listing(
    'resource "github_repository_webhook" "events" {\n'
    "  repository = github_repository.lab.name\n"
    "  active     = true\n"
    '  events     = ["issues"]\n'
    "\n"
    "  configuration {\n"
    "    url          = var.webhook_url\n"
    '    content_type = "json"\n'
    "    insecure_ssl = false\n"
    "  }\n"
    "}",
    "Ресурс webhook",
)
r.text(
    f"Ресурс показан {r.ref.on_listing(lst_hook)}: флаг active включает отправку, "
    f"список events фильтрует события {r.bib.cite('webhook-resource')}. "
    f"Пометка sensitive прячет URL из обычного вывода, но не из state "
    f"{r.bib.cite('sensitive-data')}. GitHub шлёт ping сразу при создании "
    f"webhook {r.bib.cite('testing-webhooks')}."
)
f07 = r.figure(FIG / "pr13-07-deliveries.png", "Доставки ping и issues с кодом 200")
r.text(
    f"Журнал показывает ping и issues с кодом 200 и действием opened "
    f"{r.ref.on_figure(f07)}, записи журнала доступны за последние три дня "
    f"{r.bib.cite('viewing-deliveries')}."
)

r.h1("5 Дрейф конфигурации и восстановление")
r.task("Задание 4. Ручное изменение, план с кодом 2, лечение.")
for para in TASK4_TEXT:
    r.text(para)
t_codes = r.table(CODES_ROWS, "Коды возврата детального плана")
f05 = r.figure(FIG / "pr13-05-drift.png", "План дрейфа: одно изменение, код 2")
r.text(
    f"Детальный план возвращает 2 при требуемых изменениях и 0 при их "
    f"отсутствии {r.bib.cite('plan-ref')}, значения кодов сведены "
    f"{r.ref.in_table(t_codes)}, diff false в true и счёт 0, 1, 0 видны "
    f"{r.ref.on_figure(f05)}."
)
f06 = r.figure(FIG / "pr13-06-healed.png", "Восстановление и пустой план с кодом 0")
r.text(
    f"Флаг dismiss_stale_reviews возвращён в true, повторный план пуст с кодом 0 "
    f"{r.ref.on_figure(f06)}."
)

r.h1("6 Самостоятельная работа")
r.task("Задание 5. События, отключение, HCL в Git.")
for para in SELF_TEXT:
    r.text(para)
f08 = r.figure(
    FIG / "pr13-08-events-off.png",
    "Доставка pull_request, отключение, отсутствие новых доставок",
)
r.text(
    f"Доставка pull_request с кодом 200, отключённый webhook и счёт доставок "
    f"2 в 2 после новой Issue показаны {r.ref.on_figure(f08)}."
)
lst_example = r.listing(
    (BASE / "terraform-github" / "terraform.tfvars.example").read_text(encoding="utf-8"),
    "Пример переменных с заглушками",
)
r.text(
    f"Пример переменных содержит только заглушки {r.ref.on_listing(lst_example)}."
)
f09 = r.figure(FIG / "pr13-09-final.png", "Итог: пустой план, файлы в Git, адрес noreply")
r.text(
    f"Пустой итоговый план, семь файлов в Git и адрес noreply видны "
    f"{r.ref.on_figure(f09)}, адрес беру со страницы настроек email "
    f"{r.bib.cite('email-addresses')}."
)
f12 = r.figure(FIG / "pr13-12-tfgithub.png", "Репозиторий terraform-github с HCL")
r.text(
    f"HCL и lock файл лежат в отдельном репозитории {r.ref.on_figure(f12)}, "
    f"при отказе endpoint журнал позволяет повторить отправку "
    f"{r.bib.cite('redelivering-webhooks')}."
)

r.h1("7 Ответы на контрольные вопросы")
r.task("Задание 6. Десять вопросов по разделу 9 методички.")
r.text("Ниже отвечаю на вопросы в том порядке, в котором они идут в разделе 9 методички.")
r.numbered(Q_TEXT)

r.h1("Заключение", center=True)
r.numbered(CONCLUSION_TEXT)

r.text(
    "Отказ 422 при принудительной политике Dependabot зарегистрирован "
    f"в трекере провайдера начиная с версии 6.7.0 {r.bib.cite('webhook-422')}, "
    "в личном публичном репозитории он не встретился."
)
r.bib.references()
from docx.enum.text import WD_ALIGN_PARAGRAPH as _WDAP
for _p in r.doc.paragraphs:
    if _p.style.name == "Heading 1" and "ИСПОЛЬЗОВАННЫХ ИСТОЧНИКОВ" in _p.text.upper():
        for _run in _p.runs:
            _run.font.bold = True

r.h1("Соответствие условиям перед сдачей", center=True)
t6 = r.table(T6_ROWS, "Условия перед сдачей по Таблице 6 методички")
r.text(
    f"Набор проходит по всем строкам: первый apply дал репозиторий с URL, "
    f"PR 1 прошел цепочку одобрение, сброс и повторное одобрение и слит "
    f"коммитом 99ce121, приглашение reviewer принято, три типа событий "
    f"доставлены с кодом 200, дрейф закрыт счётом 0, 1, 0 и кодом 2 "
    f"с последующим нулём, отключение подтверждено счётом 2 в 2, в Git "
    f"лежат семь файлов без секретов "
    f"{r.ref.in_table(t6)}."
)

r.h1("Примечание о стенде", center=True)
for para in STAND_TEXT:
    r.text(para)

from docx.oxml.ns import qn  # noqa: F401 (конвенция серии)


def _fix_second_section_titlepg(doc):
    """Снимает titlePg у второй секции: иначе стр. 3 без номера."""
    from docx.oxml.ns import qn as _qn
    for s in doc.sections[1:]:
        tp = s._sectPr.find(_qn("w:titlePg"))
        if tp is not None:
            s._sectPr.remove(tp)


def _fix_caption_styles(doc):
    """Подписи рисунков в курсив, подписи таблиц влево."""
    from docx.enum.text import WD_ALIGN_PARAGRAPH as _WDA
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith("Рисунок ") and " — " in t:
            p.alignment = _WDA.CENTER
            for run in p.runs:
                run.font.bold = False
                run.font.italic = True
        elif t.startswith("Таблица ") and " — " in t:
            p.alignment = _WDA.LEFT


_fix_second_section_titlepg(r.doc)
_fix_caption_styles(r.doc)
r.doc.core_properties.title = "Практическая работа №13. Terraform"
r.doc.core_properties.author = "Ляпунов Д.Д."
r.doc.core_properties.subject = "Инструменты девопс"

out = r.save(BASE / "docs" / "report.docx")
print(f"Wrote {out}")
