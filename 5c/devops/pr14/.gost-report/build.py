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
              (1, "6 Самостоятельная работа", 19),
              (1, "7 Ответы на контрольные вопросы", 21),
              (1, "Заключение", 23),
              (1, "Список использованных источников", 24)])

r.h1("Введение", center=True)
r.text("Цель работы: сформировать навыки сбора, хранения и визуализации метрик "
       "сервера и контейнеров Docker средствами Prometheus и Grafana.")
r.text("Задачи работы повторяют методичку: развернуть стек мониторинга с именованными "
       "томами, подключить Node Exporter и cAdvisor, составить запросы PromQL для CPU "
       "и RAM, собрать дашборд Grafana, измерить реакцию метрик на контролируемую "
       "нагрузку, воспроизвести и устранить остановку сбора метрик.")
r.text("Работа выполнена на учебной VM devops-vm в UTM: Ubuntu 24.04 на ARM, 2 CPU (nproc подтверждает, лог vm-cpu.log), "
       "4 ГБ RAM, адрес 192.168.64.3, доступ по SSH ключом. Готовность стенда записана "
       "в логе vm-ready.log: память 3.8Gi, свободно 3.0Gi, диск 19G, свободно 17G, "
       "нужные порты свободны. Образы подтянуты по логу vm-image-pull.log: Prometheus 3.13.5, "
       "Grafana 13.2.4, Node Exporter 1.10.2, cAdvisor 0.60.4 и Python 3.12 slim. "
       "Слушатели на адресе loopback подтверждены логом vm-ports-ready.log: порты 3000, 9090, "
       "9100 и 18080, повторный снимок командами только чтения сохранён в логе vm-prep-evidence.log. "
       "Интерфейсы открыты "
       "только через локальный проброс портов 9090 и 3000. Каталог local хранит "
       "ранние копии файлов и в эксперименте не участвует, отклонений от методички "
       "по стенду нет.")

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
               "    volumes:\n"
               "      - /:/rootfs:ro\n"
               "      - /var/run:/var/run:ro\n"
               "      - /sys:/sys:ro\n"
               "      - /var/lib/docker:/var/lib/docker:ro\n"
               "      - /var/lib/containerd:/var/lib/containerd:ro\n"
               "      - /dev/disk:/dev/disk:ro\n"
               "    devices:\n"
               "      - /dev/kmsg:/dev/kmsg\n"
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
       f"во время и после нагрузки. Флаги запуска cAdvisor повторяют параметры из документации {r.bib.cite('cad-opts')}.")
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
l5 = r.listing("NAME IMAGE STATUS\n"
               "devops-monitoring-cadvisor-1 ghcr.io/google/cadvisor:v0.60.4 Up\n"
               "devops-monitoring-grafana-1 grafana/grafana:13.2.4-ubuntu Up\n"
               "devops-monitoring-node-exporter-1 quay.io/prometheus/node-exporter:v1.10.2 Up\n"
               "devops-monitoring-prometheus-1 prom/prometheus:v3.13.5 Up\n"
               "monitoring-demo python:3.12-slim Up\n"
               "$ curl --fail http://127.0.0.1:9090/-/ready\n"
               "Prometheus Server is Ready.",
               "Пять работающих контейнеров")
r.text(f"После запуска работают пять контейнеров {r.ref.on_listing(l5)}. Первый вход в Grafana "
       "выполнен парой admin и admin, затем задан уникальный пароль, в Git и в отчет "
       "пароль не включается.")
r.text("Все четыре порта слушают только адрес loopback VM: 3000 у Grafana, 9090 у "
       "Prometheus, 9100 у Node Exporter и 18080 у cAdvisor, привязки к адресу "
       "0.0.0.0 нет. Доступ с управляющей машины идет через SSH туннель с пробросом "
       "портов 9090 и 3000 на адрес 192.168.64.3, открывать порты наружу не понадобилось.")

r.h1("3 Цели опроса и запросы PromQL")
r.task("Задание 2. Проверить targets и выполнить запросы PromQL.")
f2 = r.figure(str(FIGDIR / "fig_targets.png"), "Страница Targets, три цели в состоянии UP")
r.text(f"Страница Status и Targets показывает три цели в состоянии UP {r.ref.on_figure(f2)}: "
       "адреса опроса, время последнего сбора и пустую колонку ошибок.")
l6 = r.listing("$ curl -fsS http://127.0.0.1:9100/metrics | grep '^node_memory_MemAvailable_bytes '\n"
               "node_memory_MemAvailable_bytes 3.281854464e+09\n"
               "$ curl -fsS http://127.0.0.1:18080/metrics | grep 'monitoring-demo'\n"
               "container_memory_working_set_bytes{...name=\"monitoring-demo\"...} ...\n"
               "$ curl -s http://127.0.0.1:9090/api/v1/query?query=up\n"
               "cadvisor 1\nnode 1\nprometheus 1",
               "Метрики экспортеров и состояние опроса")
r.text(f"Оба экспортера отдают нужные ряды, а опрос возвращает единицу для всех трех "
       f"целей {r.ref.on_listing(l6)}. Успешный опрос cAdvisor сам по себе не доказывает "
       f"наличие метрик Docker {r.bib.cite('cad-prom')}: ряд monitoring-demo найден отдельно, "
       "что подтверждает обнаружение контейнеров.")
r.text("Драйвер Docker в cAdvisor на VM зарегистрировался штатно, поэтому разбор "
       "неисправностей из раздела 7 методички на стенде не понадобился.")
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
r.text(f"График запроса показывает историю доли CPU с пиком нагрузки около 16:52 "
       f"по UTC и текущим значением около 3 процентов {r.ref.on_figure(f3)}. "
       "Результат выражен в процентах и усреднен по логическим CPU VM, это не доля "
       "одного контейнера.")
t2 = r.table([["Запрос", "Результат в покое"],
              ["Доля CPU VM вне idle", "4,90 %"],
              ["Доля RAM VM", "20,23 %"],
              ["CPU monitoring-demo", "0 %"],
              ["RAM monitoring-demo", "4,27 МиБ"]],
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
       "и uid prometheus-lab. Состояние опроса подтверждено API: три ряда up по единице. "
       "Источник в интерфейсе не менялся: он задан "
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
       "задания (механизм displayName) и диапазон от 0 до 1. Соединение пропусков выключено, нули вместо "
       "пропусков не подставляются. Период 15 минут, обновление каждые 15 секунд, "
       f"имя дашборда DevOps VM, Ляпунов {r.bib.cite('graf-dash')}.")
f4 = r.figure(str(FIGDIR / "fig_dashboard.png"), "Дашборд с тремя фазами нагрузки, окно 15 минут")
r.text(f"Три фазы видны {r.ref.on_figure(f4)}: спокойный фон, всплеск Container CPU "
       "до 46 процентов и Container RAM до 73 МиБ во время нагрузки, затем возврат "
       "к нулевому CPU и единицам МиБ. Панель VM CPU поднялась с 5 до 27 процентов, "
       "панель VM RAM почти не изменилась. Панель Targets держит единицу весь "
       "эксперимент: сбор не прерывался.")
l8 = r.listing("$ sudo docker cp /tmp/load.py monitoring-demo:/tmp/load.py\n"
               "$ sudo docker compose exec -T -d demo python /tmp/load.py\n"
               "$ sudo docker stats --no-stream monitoring-demo\n"
               "monitoring-demo CPU=43.78% MEM=73.46MiB / 128MiB (57.39%)",
               "Нагрузка и мгновенный замер Docker")
r.text(f"Нагрузка заняла около 64 МиБ и держала CPU две минуты {r.ref.on_listing(l8)}. "
       "Контейнер ограничен половиной ядра и 128 МиБ, основной процесс demo продолжил "
       "работу после завершения нагрузки. Скрипт повторяет однострочник методички "
       "(тот же код, лог vm-load-script.py, 120 секунд) и скопирован через docker cp.")
t4 = r.table([["Метрика", "До нагрузки", "Во время нагрузки", "После нагрузки"],
              ["VM CPU, %", "4,90", "27,41", "3,42"],
              ["VM RAM, %", "20,23", "21,12", "18,97"],
              ["CPU monitoring-demo, %", "0", "46,37", "0"],
              ["RAM monitoring-demo, МиБ", "4,27", "73,46", "6,57"]],
             "Нагрузочный эксперимент")
r.text(f"Три фазы измерены запросами и сведены {r.ref.in_table(t4)}. Значения колонки "
       "«после» сняты через две минуты после конца нагрузки, когда окно rate уже "
       "вышло из нагрузочных точек.")
r.text("CPU контейнера вырос на 46 процентных пунктов по окну rate и до 43,78 "
       "процента по мгновенному замеру docker stats, а CPU всей VM только на 22 пункта: "
       "с 4,90 до 27,41. Причина в усреднении: формула делит суммарную активность "
       "на оба ядра VM, а лимит demo составляет половину одного ядра, то есть около "
       "четверти суммарной мощности. Память выросла с 4,27 до 73,46 МиБ: буфер 64 МиБ "
       "плюс базовый расход процесса.")
r.text("График rate не возвращается к исходному мгновенно: окно в одну минуту еще "
       "держит нагрузочные точки. Замер через сто секунд после конца показал CPU 0 "
       "при памяти 6,57 МиБ: процесс нагрузки завершился, память почти вернулась "
       "к исходной, остаток объясняется кэшем страниц.")

r.h1("5 Инцидент с экспортером")
r.task("Задание 4. Воспроизвести и устранить остановку источника метрик.")
l9 = r.listing("$ sudo docker compose stop node-exporter\n"
               "$ curl -s http://127.0.0.1:9090/api/v1/query?query=up\n"
               "cadvisor 1\nnode 0\nprometheus 1\n"
               "Targets: node down, Get \"http://127.0.0.1:9100/metrics\": "
               "dial tcp 127.0.0.1:9100: connect: connection refused",
               "Остановка Node Exporter и симптомы")
r.text(f"После остановки только Node Exporter опрос его цели упал в ноль, остальные "
       f"две цели остались в единице {r.ref.on_listing(l9)}. Страница Targets показала "
       "ошибку соединения с адресом экспортера.")
f5d = r.figure(str(FIGDIR / "fig_targets_down.png"), "Страница Targets: цель node в состоянии DOWN")
r.text(f"Страница Targets показывает цель node с нулем успешных опросов и текстом "
       f"об отказе соединения {r.ref.on_figure(f5d)}. Остальные цели зеленые.")
f5 = r.figure(str(FIGDIR / "fig_dashboard_targets.png"), "Панель Targets, провалы опроса Node Exporter")
r.text(f"Панель Targets зафиксировала падение до нуля на время остановок и возврат "
       f"к единице после запуска {r.ref.on_figure(f5)}. Новые измерения CPU и RAM VM "
       "во время простоя отсутствуют, расчет rate еще некоторое время использует "
       "прежние точки, история не удаляется.")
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
                "Ряд up (56 точек): 41 точка 1, 4 точки 0, 1 точка 1, 6 точек 0, 4 точки 1",
                "Восстановление и переходы в истории")
r.text(f"История ряда хранит переходы в обе стороны для обоих циклов остановки "
       f"и запуска {r.ref.on_listing(l10)}. Значение ноль здесь "
       "не означает выключенную VM или недоступное приложение: ряд создает сам "
       "Prometheus и отмечает только успех последнего опроса. Контейнер demo все время "
       "работал.")

r.h1("6 Самостоятельная работа")
r.task("Задание 5. Проверить сохранность данных и сохранить конфигурацию в Git.")
l11 = r.listing("$ sudo docker compose down\n$ sudo docker compose up -d\n"
                "$ curl -s -u admin:... /api/dashboards/uid/a9v6fn\n"
                "dashboard kept: DevOps VM, Ляпунов, uid a9v6fn, 5 panels\n"
                "$ curl -s .../api/v1/query?query=max_over_time(...)[2h]\n"
                "73.4609375 MiB (= пик нагрузки, история на месте)",
                "Пересоздание контейнеров без потери данных")
r.text(f"После пересоздания пароль Grafana действует, дашборд из пяти панелей на месте, "
       f"исторические ряды доступны {r.ref.on_listing(l11)}. Небольшой разрыв на время "
       "остановки ожидаем. Тома остались прежними, удалять их не понадобилось.")
r.text("Команда down останавливает и удаляет контейнеры и сеть, но оставляет тома. "
       "Вариант с флагом удаления томов стер бы историю Prometheus и базу Grafana, "
       "поэтому без нужды он не используется.")
r.text("В каталог monitoring положены пять файлов: compose, конфиг "
       "Prometheus, provisioning Grafana, выгруженный JSON дашборда с пятью панелями "
       "(uid a9v6fn, источник prometheus-lab) и краткая инструкция запуска в README. "
       "Пароли и секреты в файлы не попали, содержимое томов в Git не копируется: "
       "JSON хранит запросы и настройки, но не исторические значения. "
"Команды задания на стенде выполняются через sudo. Ветка feature/monitoring "
"с файлами monitoring слита в main через PR "
"https://github.com/slopslopus/devops-practicum/pull/1. "
"PR слит 2026-12-05, ветка удалена. "
       "Файл dashboard.json после этого обновлён экспортом с VM-стенда (uid a9v6fn).")
t6 = r.table([["Условие", "Подтверждение"],
              ["Пять контейнеров работают", "Вывод compose ps"],
              ["Порты только на loopback, пароль изменен", "Привязка 127.0.0.1, вход по новому паролю"],
              ["Три цели UP, метрики контейнеров доступны", "Targets и запросы PromQL"],
              ["Дашборд из пяти панелей", "Скриншот и JSON дашборда"],
              ["Три фазы эксперимента измерены", "Таблица, графики, замер stats"],
              ["Отказ воспроизведен и устранен", "График опроса и журнал Targets"],
              ["Данные пережили пересоздание", "Дашборд и история после down и up"],
              ["Конфигурация без секретов", "Пять файлов в monitoring, секретов нет"]],
             "Карта сдачи работы")
r.text(f"Все восемь условий приемки закрыты доказательствами {r.ref.in_table(t6)}. "
       "Факультативная панель индикатора отказа не создавалась: теория оператора "
       "сравнения разобрана в ответах на вопросы.")

r.h1("7 Ответы на контрольные вопросы")
r.numbered([
    "Prometheus собирает ряды и считает PromQL. Grafana их только рисует: панели строятся из готовых запросов. Метрики ОС отдает Node Exporter, а контейнерные cAdvisor.",
    "Опрос всегда инициирует Prometheus, в этом суть модели pull. Интервал задает частоту сбора. Таймаут режет ожидание ответа: короткий таймаут при частом опросе дает пропуски на медленных целях.",
    "Счетчик умеет только расти и сбрасывается при рестарте. Измеритель ходит в обе стороны. Скорость снимают по счетчику через rate; для измерителя памяти rate не нужен.",
    "Доля CPU контейнера считается на одно ядро. Многоядерная нагрузка легко уходит за 100 процентов. Формула CPU всей VM усредняет простой всех ядер, отсюда доля ниже.",
    "MemAvailable показывает память, доступную приложениям. Сюда входит освобождаемый кэш. Один MemFree завысил бы оценку занятого объема.",
    "Ноль означает неудачный опрос известной цели. Отсутствие ряда означает другое: такой цели или меток нет вообще. Ни то ни другое о здоровье приложения ничего не говорит.",
    "В режиме host контейнеры делят сеть VM. Адрес loopback у всех общий. Grafana стучится в Prometheus как в соседний процесс на том же loopback.",
    "Экспортер cAdvisor читает cgroups и Docker. Отсюда открытый хост и сокет. Монтирование только для чтения API не урезает: через сокет доступны все операции демона.",
    "Ряды живут в именованном томе Prometheus, а не в контейнере. Остановка службы обрывает только новые точки. Старые лежат до конца срока хранения.",
    "Тома хранят ряды Prometheus и базу Grafana. Выгруженный JSON описывает лишь дашборд. Истории значений в нем нет, поэтому заменой резервной копии он не служит.",
])

r.h1("Заключение", center=True)
r.numbered([
    "Стек из пяти служб поднят на именованных томах. Конфиги проверены утилитой promtool. Лежат они в каталоге monitoring.",
    "Три цели висят в UP. Четыре запроса PromQL возвращают значения, а метрики контейнера demo подтверждают обнаружение Docker.",
    "Дашборд из пяти панелей собран. Нагрузка измерена в трех фазах. Инцидент с остановкой экспортера воспроизведен и закрыт.",
    "Пересоздание контейнеров данные пережили. Пароль, дашборд и история на месте.",
])

r.bib.references()
r.save(str(DOCX))
