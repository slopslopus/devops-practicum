# Мониторинг DevOps VM (ПР-14)

Стек наблюдаемости: Prometheus, Grafana, Node Exporter, cAdvisor, учебный
контейнер `demo` (`monitoring-demo`). Конфигурация повторяет методичку ПР-14.

## Состав

- `compose.yml` — пять служб и два именованных тома;
- `prometheus.yml` — опрос трёх целей каждые 15 с, хранение 7 сут / 1 ГБ;
- `datasources.yml` — provisioning источника Prometheus (`uid: prometheus-lab`);
- `dashboard.json` — экспорт дашборда «DevOps VM — Ляпунов», пять панелей;
- `local/` в каталоге работы — копии для проверки на macOS (bridge вместо host).

## Запуск (Linux VM)

```bash
cd ~/monitoring
sudo docker compose config -q
sudo docker compose run --rm --no-deps --entrypoint /bin/promtool \
  prometheus check config /etc/prometheus/prometheus.yml
sudo docker compose up -d
sudo docker compose ps
curl --fail http://127.0.0.1:9090/-/ready
```

Доступ с хоста — только через SSH-туннель, порты наружу не открывать:

```bash
ssh -i ~/.ssh/devops_vm -N -o ExitOnForwardFailure=yes \
  -L 127.0.0.1:9090:127.0.0.1:9090 \
  -L 127.0.0.1:3000:127.0.0.1:3000 devops@192.168.64.3
```

Далее: `http://127.0.0.1:9090` (Prometheus), `http://127.0.0.1:3000` (Grafana,
первый вход admin/admin, затем задать свой пароль, в Git его не класть).

## Остановка

```bash
sudo docker compose down     # тома prometheus-data и grafana-data остаются
```

`down -v` удаляет тома вместе с историей метрик и дашбордами — без нужды
не использовать.
