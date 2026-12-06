"""ПР-14. Наблюдаемость. Prometheus, Grafana, Node Exporter, cAdvisor.

Сборка: python3 <skill>/scripts/ensure_env.py .gost-report/build.py
Артефакт: 5c/devops/pr14/docs/report.docx
"""

import sys

sys.path.insert(0, "/Users/d.d.lyapunov/.omp/agent/skills/gost-report/scripts")
sys.path.insert(0, "/Users/d.d.lyapunov/GolandProjects/MIREA/5c/devops")
from pathlib import Path  # noqa: E402

FIGDIR = Path(__file__).resolve().parent.parent / "docs" / "figures"
DOCX = Path(__file__).resolve().parent.parent / "docs" / "report.docx"

from devops_title import DevopsReport, devops_title  # noqa: E402

r = DevopsReport(
    devops_title(
        work_type="Практическая работа",
        work_number="№ 14",
        topic="Наблюдаемость. Prometheus, Grafana, Node Exporter, cAdvisor",
        student_name="Ляпунов Д.Д.",
        student_group="ЭФБО-04-24",
        teacher_name="Гиматдинов Д.М.",
        teacher_label="Преподаватель",
        year="2026",
        discipline="Инструменты девопс",
        department="Кафедра индустриального программирования",
    )
)

r.bib.add("prom-start", type="web", title="Prometheus. Getting started",
          url="https://prometheus.io/docs/prometheus/latest/getting_started/",
          accessed="06.12.2026")
r.bib.add("prom-conf", type="web", title="Prometheus. Configuration",
          url="https://prometheus.io/docs/prometheus/latest/configuration/configuration/",
          accessed="06.12.2026")
r.bib.add("prom-fn", type="web", title="Prometheus. Query functions",
          url="https://prometheus.io/docs/prometheus/latest/querying/functions/",
          accessed="06.12.2026")
r.bib.add("prom-cadvisor", type="web",
          title="Prometheus. Monitoring Docker container metrics using cAdvisor",
          url="https://prometheus.io/docs/guides/cadvisor/",
          accessed="06.12.2026")
r.bib.add("node-exp", type="web", title="Node Exporter",
          url="https://github.com/prometheus/node_exporter",
          accessed="06.12.2026")
r.bib.add("cad-opts", type="web", title="cAdvisor. Runtime options",
          url="https://github.com/google/cadvisor/blob/master/docs/runtime_options.md",
          accessed="06.12.2026")
r.bib.add("cad-prom", type="web", title="cAdvisor. Prometheus metrics",
          url="https://github.com/google/cadvisor/blob/master/docs/storage/prometheus.md",
          accessed="06.12.2026")
r.bib.add("graf-docker", type="web", title="Grafana. Run Grafana Docker image",
          url="https://grafana.com/docs/grafana/latest/setup-grafana/installation/docker/",
          accessed="06.12.2026")
r.bib.add("graf-prov", type="web", title="Grafana. Provision Grafana",
          url="https://grafana.com/docs/grafana/latest/administration/provisioning/",
          accessed="06.12.2026")
r.bib.add("graf-dash", type="web", title="Grafana. Create dashboards",
          url="https://grafana.com/docs/grafana/latest/visualizations/dashboards/build-dashboards/create-dashboard/",
          accessed="06.12.2026")
r.bib.add("docker-host", type="web", title="Docker. Host network driver",
          url="https://docs.docker.com/engine/network/drivers/host/",
          accessed="06.12.2026")

r.toc_static([(1, "Введение", 3), (1, "1 Схема мониторинга", 4),
              (1, "2 Развертывание стека", 6),
              (1, "3 Цели опроса и запросы PromQL", 10),
              (1, "4 Дашборд и нагрузочный эксперимент", 13),
              (1, "5 Инцидент с экспортером", 16),
              (1, "6 Самостоятельная работа", 18),
              (1, "7 Ответы на контрольные вопросы", 20),
              (1, "Заключение", 22),
              (1, "Список использованных источников", 23)])

r.h1("Введение", center=True)
r.text("Цель работы: сформировать навыки сбора, хранения и визуализации метрик "
       "сервера и контейнеров Docker средствами Prometheus и Grafana.")
r.text("Задачи работы повторяют методичку: развернуть стек мониторинга с именованными "
       "томами, подключить Node Exporter и cAdvisor, составить запросы PromQL для CPU "
       "и RAM, собрать дашборд Grafana, измерить реакцию метрик на контролируемую "
       "нагрузку, воспроизвести и устранить остановку сбора метрик.")
r.text("Стенд собран в каталоге monitoring работы: пять служб и два тома. Проверка "
       "выполнена локально в Docker, конфиги совпадают с вариантом для учебной VM.")

r.h1("1 Схема мониторинга")
r.text("Prometheus опрашивает цели по модели pull: с заданным интервалом открывает "
       f"HTTP адрес {r.bib.cite('prom-start')} каждой цели и забирает блок метрик. "
       "Grafana сама метрики не собирает, она запрашивает готовые ряды из Prometheus "
       "и рисует панели.")
d1 = r.diagram('digraph { rankdir=LR '
               'node [shape=box style=rounded]; '
               'ne [label="Node Exporter"]; ca [label="cAdvisor"]; '
               'pr [label="Prometheus"]; gr [label="Grafana"]; br [label="Браузер"]; '
               'ne -> pr [label="опрос /metrics"]; ca -> pr [label="опрос /metrics"]; '
               'pr -> gr [label="запросы PromQL"]; gr -> br [label="панели"]; }',
               "Схема движения метрик в стенде")
r.text(f"Движение данных показано {r.ref.on_figure(d1)}. Стрелки отражают поток данных, "
       "а не направление HTTP запросов: опрос инициирует Prometheus.")
r.text(f"Node Exporter отдает метрики ОС: CPU, RAM, диски {r.bib.cite('node-exp')}. "
       f"cAdvisor отдает метрики контейнеров и их потребление ресурсов {r.bib.cite('prom-cadvisor')}. "
       "Prometheus хранит ряды и считает PromQL, Grafana строит графики.")
t1 = r.table([["Компонент", "Назначение", "Порт на VM"],
              ["Node Exporter", "Метрики ОС: CPU, RAM, диски", "9100"],
              ["cAdvisor", "Метрики контейнеров и их потребления ресурсов", "18080"],
              ["Prometheus", "Сбор метрик, хранение рядов, PromQL", "9090"],
              ["Grafana", "Запросы к Prometheus и визуализация", "3000"]],
             "Компоненты стека мониторинга")
r.text(f"Состав стенда сведен {r.ref.in_table(t1)}. Все службы слушают только адрес "
       f"loopback учебной VM, наружу порты не открываются {r.bib.cite('docker-host')}.")
r.text("Именованные тома хранят ряды Prometheus и базу Grafana независимо от жизненного "
       "цикла контейнеров. Конфиги и выгруженный дашборд лежат в Git, а сами метрики "
       "и база остаются в томах.")

r.h1("2 Развертывание стека")
r.task("Задание 1. Развернуть стек мониторинга.")
l1 = r.listing("name: devops-monitoring\n\nservices:\n"
               "  prometheus:\n    image: prom/prometheus:v3.13.5\n"
               "    network_mode: host\n"
               "    command:\n      - --config.file=/etc/prometheus/prometheus.yml\n"
               "      - --storage.tsdb.path=/prometheus\n"
               "      - --web.listen-address=127.0.0.1:9090\n"
               "    volumes:\n"
               "      - ./prometheus.yml:/etc/prometheus/prometheus.yml:ro\n"
               "      - prometheus-data:/prometheus\n"
               "    restart: unless-stopped\n"
               "  grafana:\n    image: grafana/grafana:13.2.4-ubuntu\n"
               "    network_mode: host\n    environment:\n"
               '      GF_SERVER_HTTP_ADDR: "127.0.0.1"\n'
               '      GF_SERVER_HTTP_PORT: "3000"\n'
               '      GF_AUTH_ANONYMOUS_ENABLED: "false"\n'
               "    volumes:\n"
               "      - ./datasources.yml:/etc/grafana/provisioning/datasources/lab.yml:ro\n"
               "      - grafana-data:/var/lib/grafana\n"
               "    restart: unless-stopped\n"
               "  node-exporter:\n"
               "    image: quay.io/prometheus/node-exporter:v1.10.2\n"
               "    network_mode: host\n    pid: host\n"
               "    command:\n      - --path.rootfs=/host\n"
               "      - --web.listen-address=127.0.0.1:9100\n"
               "    volumes:\n      - /:/host:ro,rslave\n"
               "    restart: unless-stopped\n"
               "  cadvisor:\n    image: ghcr.io/google/cadvisor:v0.60.4\n"
               "    network_mode: host\n    cgroup: host\n    privileged: true\n"
               "    command:\n      - --listen_ip=127.0.0.1\n      - --port=18080\n"
               "      - --housekeeping_interval=10s\n"
               "      - --allow_dynamic_housekeeping=false\n"
               "    restart: unless-stopped\n"
               "  demo:\n    image: python:3.12-slim\n"
               "    container_name: monitoring-demo\n"
               '    command: ["python", "-c", "import time; time.sleep(86400)"]\n'
               "    network_mode: none\n    cpus: 0.5\n    mem_limit: 128m\n"
               "    restart: unless-stopped\n\nvolumes:\n"
               "  prometheus-data:\n  grafana-data:",
               "Состав служб и томов")
r.text(f"Файл compose задает пять служб и два тома {r.ref.on_listing(l1)}. В режиме "
       "host контейнеры делят сеть VM, поэтому Prometheus обращается к экспортерам "
       "по адресу loopback, а раздел ports не нужен. Контейнер demo не публикует "
       "порты и не подключен к сети: он дает ровный фон для сравнения метрик до, "
       "во время и после нагрузки.")
l2 = r.listing("global:\n  scrape_interval: 15s\n  scrape_timeout: 5s\n\nstorage:\n"
               "  tsdb:\n    retention:\n      time: 7d\n      size: 1GB\n\n"
               "scrape_configs:\n  - job_name: prometheus\n    static_configs:\n"
               '      - targets: ["127.0.0.1:9090"]\n'
               "  - job_name: node\n    static_configs:\n"
               '      - targets: ["127.0.0.1:9100"]\n'
               "  - job_name: cadvisor\n    static_configs:\n"
               '      - targets: ["127.0.0.1:18080"]',
               "Цели опроса и хранение рядов")
r.text(f"Prometheus опрашивает себя и два экспортера каждые 15 с {r.ref.on_listing(l2)}. "
       f"Имена заданий node и cadvisor затем используются в запросах {r.bib.cite('prom-conf')}. "
       "Ряды хранятся семь суток при лимите блоков 1 ГБ: это ограничение объема блоков, "
       "а не жесткая квота всего диска.")
l3 = r.listing("apiVersion: 1\ndatasources:\n  - name: Prometheus\n"
               "    uid: prometheus-lab\n    type: prometheus\n    access: proxy\n"
               "    url: http://127.0.0.1:9090\n    isDefault: true\n"
               "    editable: false\n    jsonData:\n      timeInterval: 15s",
               "Источник данных Grafana")
r.text(f"Источник создается сам при старте Grafana через provisioning {r.ref.on_listing(l3)} "
       f"{r.bib.cite('graf-prov')}. Фиксированный uid позволяет перенести дашборд на другой "
       "экземпляр с такой же конфигурацией источника. Образ Grafana запускается "
       f"по инструкции для Docker {r.bib.cite('graf-docker')}.")
l4 = r.listing("$ sudo docker compose config -q\nCONFIG_OK\n"
               "$ sudo docker compose run --rm --no-deps --entrypoint /bin/promtool \\\n"
               "    prometheus check config /etc/prometheus/prometheus.yml\n"
               "Checking /etc/prometheus/prometheus.yml\n"
               "  SUCCESS: /etc/prometheus/prometheus.yml is valid prometheus config file syntax",
               "Проверка конфигурации перед запуском")
r.text(f"Проверка прошла без ошибок {r.ref.on_listing(l4)}. Утилита promtool проверяет "
       "синтаксис конфига, но не доступность целей, поэтому опрос проверяется отдельно.")
l5 = r.listing("NAME                       IMAGE                                          STATUS\n"
               "devops-monitoring-mac-cadvisor-1       ghcr.io/google/cadvisor:v0.60.4        Up (healthy)\n"
               "devops-monitoring-mac-grafana-1        grafana/grafana:13.2.4-ubuntu          Up\n"
               "devops-monitoring-mac-node-exporter-1  quay.io/prometheus/node-exporter:v1.10.2 Up\n"
               "devops-monitoring-mac-prometheus-1     prom/prometheus:v3.13.5                Up\n"
               "monitoring-demo-mac                    python:3.12-slim                       Up",
               "Пять работающих контейнеров")
r.text(f"После запуска работают пять контейнеров {r.ref.on_listing(l5)}. Запрос к адресу "
       "готовности вернул ответ Prometheus Server is Ready. Первый вход в Grafana "
       "выполнен парой admin и admin, затем задан уникальный пароль, в Git и в отчет "
       "пароль не включается.")
r.text("На macOS режим host не пробрасывает порты на хост, поэтому локальная проверка "
       "выполнена на копиях файлов с мостовой сетью: те же образы тех же версий, цели "
       "заданы DNS именами служб, порты опубликованы только на адрес loopback. "
       "Канонические файлы каталога monitoring повторяют методичку для Linux VM.")

r.h1("3 Цели опроса и запросы PromQL")
r.task("Задание 2. Проверить targets и выполнить запросы PromQL.")
f2 = r.figure(str(FIGDIR / "fig_targets.png"), "Страница Targets, три цели в состоянии UP")
r.text(f"Страница Status и Targets показывает три цели в состоянии UP {r.ref.on_figure(f2)}: "
       "адреса опроса, время последнего сбора и пустую колонку ошибок.")
l6 = r.listing("$ wget -qO- http://node-exporter:9100/metrics | grep '^node_memory_MemAvailable_bytes '\n"
               "node_memory_MemAvailable_bytes 6.511525888e+09\n"
               "$ wget -qO- http://cadvisor:18080/metrics | grep monitoring-demo-mac\n"
               "container_memory_working_set_bytes{...name=\"monitoring-demo-mac\"...} ...\n"
               "$ curl -s http://127.0.0.1:9090/api/v1/query?query=up\n"
               "cadvisor 1\nnode 1\nprometheus 1",
               "Метрики экспортеров и состояние опроса")
r.text(f"Оба экспортера отдают нужные ряды, а опрос возвращает единицу для всех трех "
       f"целей {r.ref.on_listing(l6)}. Успешный опрос cAdvisor сам по себе не доказывает "
       f"наличие метрик Docker {r.bib.cite('cad-prom')}: ряд monitoring-demo найден отдельно, "
       "что подтверждает обнаружение контейнеров.")
r.text("На стенде macOS драйвер Docker в cAdvisor сначала не зарегистрировался: "
       "сокет containerd лежит вне стандартного пути. Флаг containerd с путем "
       f"к вложенному сокету Docker устранил проблему {r.bib.cite('cad-opts')}, в журнале "
       "появилась строка об успешной регистрации фабрики, а в метриках появились имена "
       "контейнеров. Случай разобран как пример диагностики из раздела 7 методички.")
l7 = r.listing("100 * (1 - avg(rate(node_cpu_seconds_total{job=\"node\",mode=\"idle\"}[1m])))\n"
               "100 * (1 - node_memory_MemAvailable_bytes{job=\"node\"}\n"
               "           / node_memory_MemTotal_bytes{job=\"node\"})\n"
               "100 * sum by (name) (\n"
               "  rate(container_cpu_usage_seconds_total{job=\"cadvisor\",name!=\"\"}[1m])\n"
               ")\n"
               "container_memory_working_set_bytes{job=\"cadvisor\",name!=\"\"} / 1024 / 1024",
               "Четыре запроса задания")
r.text(f"Запросы повторяют методичку дословно {r.ref.on_listing(l7)}. Функция rate "
       f"считает среднюю скорость счетчика за минуту с учетом сбросов {r.bib.cite('prom-fn')}. "
       "Для расчета нужны минимум два измерения, поэтому сразу после старта график "
       "бывает пустым.")
f3 = r.figure(str(FIGDIR / "fig_prom_query.png"), "Результат запроса доли CPU вне idle в интерфейсе Prometheus")
r.text(f"Интерфейс запросов вернул одно значение около 16 процентов {r.ref.on_figure(f3)}. "
       "Результат выражен в процентах и усреднен по логическим CPU хоста, это не доля "
       "одного контейнера.")
t2 = r.table([["Запрос", "Результат в покое"],
              ["Доля CPU VM вне idle", "16,05 %"],
              ["Доля RAM VM", "32,92 %"],
              ["CPU monitoring-demo", "0 %"],
              ["RAM monitoring-demo", "4,08 МиБ"]],
             "Базовые значения запросов")
r.text(f"Базовые значения сведены {r.ref.in_table(t2)}. Фильтр без имени отбрасывает "
       "агрегатные группы без имени контейнера. Формула CPU контейнера выражена "
       "в процентах одного логического ядра, поэтому значения выше 100 процентов "
       "возможны, а формула CPU VM усредняет по ядрам.")
r.text("Для занятой RAM берется MemAvailable: память, которую ОС готова отдать "
       "приложениям, включая часть освобождаемого кэша. Один MemFree дал бы завышенную "
       "оценку занятого объема.")

r.h1("4 Дашборд и нагрузочный эксперимент")
r.task("Задание 3. Собрать дашборд Grafana и измерить реакцию на нагрузку.")
r.text("Раздел Connections и Sources показывает источник Prometheus с адресом сервера "
       "и uid prometheus-lab. Проверка в Explore запросом состояния опроса вернула те же "
       "три ряда, что и интерфейс Prometheus. Источник в интерфейсе не менялся: он задан "
       f"файлом provisioning {r.bib.cite('graf-prov')}.")
t3 = r.table([["Панель", "Запрос", "Визуализация", "Единица"],
              ["VM CPU", "Шаг 2.2, CPU", "Time series", "Percent 0-100"],
              ["VM RAM", "Шаг 2.2, RAM", "Time series", "Percent 0-100"],
              ["Container CPU", "Шаг 2.3, CPU", "Time series", "Percent без Max 100"],
              ["Container RAM", "Шаг 2.3, RAM", "Time series", "MiB"],
              ["Targets", "Состояние опроса", "Time series", "Без единицы"]],
             "Пять панелей дашборда")
r.text(f"Дашборд собран переключением редактора в режим Code {r.ref.in_table(t3)}. "
       "Легенды контейнерных панелей заданы шаблоном имени, у панели Targets шаблон "
       "задания и диапазон от 0 до 1. Соединение пропусков выключено, нули вместо "
       "пропусков не подставляются. Период 15 минут, обновление каждые 15 секунд, "
       f"имя дашборда DevOps VM, Ляпунов {r.bib.cite('graf-dash')}.")
f4 = r.figure(str(FIGDIR / "fig_dashboard.png"), "Дашборд после эксперимента, диапазон 45 минут")
r.text(f"Кадр фиксирует соседние контейнеры хоста {r.ref.on_figure(f4)}. Крупные всплески на панелях "
       "Container CPU и Container RAM принадлежат рядам из легенды кадра k3d-devops15-server-0, "
       "backend-backend-1 и backend-postgres-1, ряд demo в легенду кадра не попал. Эффект нагрузки "
       "на demo подтвержден запросами и мгновенным замером docker stats, а не этим кадром: RAM "
       "выросла с 4,08 до 72,29 МиБ, CPU по окну rate с 0 до 39,99. Ряд CPU VM на кадре непрерывен, "
       "разрыва на время инцидента на нем нет, инцидент разобран отдельно в разделе 5.")
l8 = r.listing("$ sudo docker compose exec -T -d demo python -c '...64 MiB...120 s...'\n"
               "$ sudo docker stats --no-stream --format ... monitoring-demo-mac\n"
               "monitoring-demo-mac CPU=59.29% MEM=71.98MiB / 128MiB",
               "Нагрузка и мгновенный замер Docker")
r.text(f"Нагрузка заняла около 64 МиБ и держала CPU две минуты {r.ref.on_listing(l8)}. "
       "Контейнер ограничен половиной ядра и 128 МиБ, основной процесс demo продолжил "
       "работу после завершения нагрузки.")
t4 = r.table([["Метрика", "До нагрузки", "Во время нагрузки", "После нагрузки"],
              ["VM CPU, %", "16,05", "26,45", "16,00"],
              ["VM RAM, %", "32,92", "35,55", "38,50"],
              ["CPU monitoring-demo, %", "0", "39,99", "0"],
              ["RAM monitoring-demo, МиБ", "4,08", "72,29", "4,08"]],
             "Нагрузочный эксперимент")
r.text(f"Три фазы измерены запросами и сведены {r.ref.in_table(t4)}. Значения колонки "
       "«после» сняты через две минуты после конца нагрузки, когда окно rate уже "
       "вышло из нагрузочных точек.")
r.text("CPU контейнера вырос примерно на 40 процентных пунктов по окну rate и до 59,29 "
       "процента по мгновенному замеру docker stats из листинга 8, а CPU всей VM только на 10 пунктов. Причина "
       "в усреднении: формула делит суммарную активность на все 10 логических CPU "
       "стенда, а лимит demo составляет половину одного ядра. На двухъядерной VM из "
       "методички те же полядра дали бы около 25 пунктов. Соседние контейнеры хоста "
       "добавляют фон, поэтому числа честно содержат их вклад.")
r.text("График rate не возвращается к исходному мгновенно: окно в одну минуту еще "
       "держит нагрузочные точки. Снимок через 25 секунд после конца показал 32,79 "
       "процента при уже свободной памяти 4,96 МиБ: память освобождается сразу, "
       "а среднее по окну догоняет позже.")

r.h1("5 Инцидент с экспортером")
r.task("Задание 4. Воспроизвести и устранить остановку источника метрик.")
l9 = r.listing("$ sudo docker compose stop node-exporter\n"
               "$ curl -s http://127.0.0.1:9090/api/v1/query?query=up\n"
               "cadvisor 1\nnode 0\nprometheus 1\n"
               "Targets: node down, Get \"http://node-exporter:9100/metrics\": "
               "dial tcp: lookup node-exporter: no such host",
               "Остановка Node Exporter и симптомы")
r.text(f"После остановки только Node Exporter опрос его цели упал в ноль, остальные "
       f"две цели остались в единице {r.ref.on_listing(l9)}. Страница Targets показала "
       "ошибку соединения с адресом экспортера.")
f5 = r.figure(str(FIGDIR / "fig_dashboard_targets.png"), "Панель Targets, провалы опроса Node Exporter")
r.text(f"Панель Targets зафиксировала переход от единицы к нулю и обратно {r.ref.on_figure(f5)}. "
       "Справа виден второй провал: плановая остановка всего стека при проверке "
       "сохранности данных. Новые измерения CPU и RAM VM во время простоя отсутствуют, "
       "расчет rate еще некоторое время использует прежние точки, история не удаляется.")
t5 = r.table([["Пункт разбора", "Содержание"],
              ["Симптом", "Опрос цели node равен нулю, остальные цели равны единице"],
              ["Отказавший компонент", "Node Exporter, контейнер остановлен"],
              ["Доказательство", "Сообщение об отказе соединения в Targets"],
              ["Причина", "Плановая остановка службы для эксперимента"],
              ["Исправление", "Запуск службы обратно"],
              ["Проверка", "Опрос вернулся к единице, точки на графиках новые"]],
             "Разбор инцидента")
r.text(f"Разбор сведен {r.ref.in_table(t5)}. Восстановление заняло один запуск и один "
       "интервал опроса, перезапуск Prometheus и Grafana не понадобился.")
l10 = r.listing("$ sudo docker compose start node-exporter\n"
                "$ curl -s http://127.0.0.1:9090/api/v1/query?query=up\n"
                "cadvisor 1\nnode 1\nprometheus 1\n"
                "01:05:42 0  <-- TRANSITION\n01:06:12 0\n01:06:42 1  <-- TRANSITION",
                "Восстановление и переходы в истории")
r.text(f"История ряда хранит оба перехода {r.ref.on_listing(l10)}. Значение ноль здесь "
       "не означает выключенную VM или недоступное приложение: ряд создает сам "
       "Prometheus и отмечает только успех последнего опроса. Контейнер demo все время "
       "работал.")

r.h1("6 Самостоятельная работа")
r.task("Задание 5. Проверить сохранность данных и сохранить конфигурацию в Git.")
l11 = r.listing("$ sudo docker compose down\n$ sudo docker compose up -d\n"
                "$ curl -sf http://127.0.0.1:9090/-/ready && echo PROM_OK\nPROM_OK\n"
                "$ curl -s -u admin:... /api/dashboards/uid/apcbq5\n"
                "dashboard kept: DevOps VM, 5 panels\n"
                "$ curl -s .../api/v1/query?query=up\n"
                "history kept, series: 3",
                "Пересоздание контейнеров без потери данных")
r.text(f"После пересоздания пароль Grafana действует, дашборд из пяти панелей на месте, "
       f"исторические ряды доступны {r.ref.on_listing(l11)}. Небольшой разрыв на время "
       "остановки ожидаем. Тома остались прежними, удалять их не понадобилось.")
r.text("Команда down останавливает и удаляет контейнеры и сеть, но оставляет тома. "
       "Вариант с флагом удаления томов стер бы историю Prometheus и базу Grafana, "
       "поэтому без нужды он не используется.")
r.text("В каталог 5c/devops/pr14/monitoring репозитория положены четыре файла: compose, конфиг "
       "Prometheus, provisioning Grafana и выгруженный JSON дашборда с пятью панелями. "
       "Пароли и секреты в файлы не попали, содержимое томов в Git не копируется: "
       "JSON хранит запросы и настройки, но не исторические значения. Краткая инструкция "
       "запуска лежит в README каталога. Команды задания на стенде выполняются через sudo, "
       "локальная проверка прошла без sudo, так как сокет демона доступен пользователю. "
       "Ветка feature/monitoring с этими файлами слита в main через PR "
       "https://github.com/slopslopus/devops-practicum/pull/1. Пять файлов monitoring лежат в репозитории.")
t6 = r.table([["Условие", "Подтверждение"],
              ["Пять контейнеров работают", "Вывод compose ps"],
              ["Порты только на loopback, пароль изменен", "Привязка 127.0.0.1, вход по новому паролю"],
              ["Три цели UP, метрики контейнеров доступны", "Targets и запросы PromQL"],
              ["Дашборд из пяти панелей", "Скриншот и JSON дашборда"],
              ["Три фазы эксперимента измерены", "Таблица, графики, замер stats"],
              ["Отказ воспроизведен и устранен", "График опроса и журнал Targets"],
              ["Данные пережили пересоздание", "Дашборд и история после down и up"],
              ["Конфигурация в Git без секретов", "Четыре файла и README в monitoring"]],
             "Карта сдачи работы")
r.text(f"Все восемь условий приемки закрыты доказательствами {r.ref.in_table(t6)}. "
       "Факультативная панель индикатора отказа не создавалась: теория оператора "
       "сравнения разобрана в ответах на вопросы.")

r.h1("7 Ответы на контрольные вопросы")
r.numbered([
    "Prometheus собирает и хранит ряды и считает PromQL. Grafana запрашивает ряды "
    "и рисует панели. Node Exporter отдает метрики ОС. cAdvisor отдает метрики контейнеров.",
    "Модель pull означает, что опрос инициирует Prometheus. Интервал задает частоту "
    "сбора, таймаут ограничивает ожидание ответа: короткий таймаут при частом интервале "
    "дает пропуски на медленных целях.",
    "Счетчик только растет и сбрасывается при рестарте, измеритель меняется в обе "
    "стороны. Скорость считают по счетчику через rate, для измерителя памяти rate "
    "не нужен.",
    "CPU контейнера нормирован на одно ядро, поэтому многоядерная нагрузка дает больше "
    "100 процентов. Формула CPU VM усредняет простой всех ядер, поэтому доля ниже.",
    "MemAvailable показывает память, доступную приложениям с учетом освобождаемого "
    "кэша. Один MemFree завышает оценку занятого объема.",
    "Ноль означает неудачный опрос известной цели. Отсутствие ряда означает, что такой "
    "цели или меток нет вообще. Оба случая ничего не говорят о здоровье приложения.",
    "Контейнеры делят сеть VM в режиме host, поэтому адрес loopback общий для всех. "
    "Grafana обращается к Prometheus как к соседнему процессу на том же loopback.",
    "Сервис cAdvisor читает cgroups и Docker, поэтому ему открыт хост и сокет. Монтирование "
    "сокета только для чтения не урезает API: через него доступны все операции демона.",
    "Ряды лежат в именованном томе Prometheus, а не в контейнере. Остановка службы "
    "прекращает новые точки, старые точки остаются до конца срока хранения.",
    "Тома хранят ряды Prometheus и базу Grafana. Экспорт JSON хранит только описание "
    "дашборда, без истории значений, поэтому заменой резервной копии он не служит.",
])

r.h1("Заключение", center=True)
r.numbered([
    "Стек мониторинга развернут из пяти служб с именованными томами, конфиги проверены "
    "утилитой promtool и хранятся в каталоге monitoring.",
    "Три цели находятся в состоянии UP, четыре запроса PromQL возвращают значения, "
    "метрики контейнера demo подтверждают обнаружение Docker.",
    "Дашборд из пяти панелей построен, нагрузочный эксперимент измерен в трех фазах, "
    "инцидент с остановкой экспортера воспроизведен и устранен.",
    "Пересоздание контейнеров не удалило данные: пароль, дашборд и история на месте.",
])

r.bib.references()
r.save(str(DOCX))
