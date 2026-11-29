# Домашнее задание 15 «Система сбора логов Elastic Stack» - Юртаева Софья Вячеславовна

## Задание 1. Запуск Elastic Stack

Стенд Elastic Stack 8.7.0 собран на основе [файлов help](help) из задания. Docker Compose запускает пять сервисов.

| Сервис | Назначение |
| --- | --- |
| `es-hot` | Узел Elasticsearch с ролями `master`, `data_content` и `data_hot` |
| `es-warm` | Узел того же кластера с ролями `master` и `data_warm` |
| `logstash` | Принимает Beats на порту 5046 и JSON-события по TCP на порту 5044 |
| `filebeat` | Читает журналы Docker, разбирает JSON учебного приложения и передаёт события в Logstash |
| `kibana` | Показывает индексы и позволяет искать события в Discover |

Команды запуска выполняются из каталога с отчётом.

```bash
docker compose -p elk-homework -f help/docker-compose.yml up -d
docker ps --filter label=com.docker.compose.project=elk-homework
```

Kibana доступна по адресу `http://127.0.0.1:5601`. Опубликованные порты стенда привязаны к loopback. В нодах Elasticsearch отключён mmap, поэтому для запуска в Docker Desktop не требуется менять `vm.max_map_count` виртуальной машины.

На снимке показан фактический вывод `docker ps` с фильтром по Compose-проекту. Время отсчитано от запуска последнего из пяти сервисов.

![Вывод docker ps через пять минут после запуска пяти контейнеров](screenshots/docker-ps.png)

![Интерфейс Kibana и список Data Views](screenshots/kibana-data-views.png)

## Задание 2. Индексы и поиск в Discover

Учебный генератор запускается отдельно. Он пишет случайные события в stdout, а Docker сохраняет их через драйвер `json-file`.

```bash
docker compose -p elk-homework -f help/docker-compose.yml run --rm some_application
```

Filebeat выбирает строки с маркером `elk-homework-pinger` из контейнерных журналов Docker. Logstash записывает их в `logstash-docker-*`. Для проверки второго входа в отдельном терминале отправил JSON-строку напрямую в Logstash.

```bash
printf '%s\n' '{"service":{"name":"elk-homework-tcp"},"message":"JSON received via TCP","event":{"action":"tcp-check"}}' | nc -w 2 127.0.0.1 5044
```

Elasticsearch создал индексы `logstash-docker-2026.11.29` и `logstash-tcp-2026.11.29`. В Kibana созданы два Data View в **Stack Management → Data Views**. Оба используют `@timestamp` для выбора периода.

| Data View | Шаблон индекса | Запрос KQL |
| --- | --- | --- |
| Docker logs | `logstash-docker-*` | `demo.level : "ERROR"` |
| TCP JSON logs | `logstash-tcp-*` | `service.name : "elk-homework-tcp"` |

В **Discover** первый запрос оставляет ошибки учебного контейнера. В таблицу добавлены столбцы `demo.level` и `demo.message`. Второй запрос находит контрольное событие `tcp-check`.

![Discover с фильтром уровня ERROR для логов Docker](screenshots/kibana-discover.png)

![Discover с контрольным JSON-событием из TCP-входа](screenshots/kibana-tcp.png)
