# TaskFlow API

TaskFlow API — учебный проект на Python. Это REST API для управления пользователями, проектами, задачами, метками и комментариями.

Приложение использует PostgreSQL для хранения данных. Запуск приложения и базы данных настроен через Docker Compose. Для работы с базой используются SQLAlchemy и Alembic.

## Используемые технологии

- Python 3.12
- FastAPI
- PostgreSQL 16
- SQLAlchemy 2
- Alembic
- Docker и Docker Compose
- Pytest
- Flake8 и Ruff
- GitHub Actions

## Запуск проекта

Для запуска понадобится установленный Docker Desktop.

1. Клонировать репозиторий:

```bash
git clone https://github.com/Pewo4ever/taskflow_api.git
cd taskflow_api
```

2. Создать файл `.env` на основе `.env.example`.

Пример настроек:

```env
POSTGRES_USER=taskflow
POSTGRES_PASSWORD=taskflow
POSTGRES_DB=taskflow
DATABASE_URL=postgresql+psycopg2://taskflow:taskflow@db:5432/taskflow
LOG_LEVEL=INFO
```

3. Запустить приложение:

```bash
docker compose up --build -d
```

При запуске API применяются миграции базы данных.

## Проверка работы

После запуска приложения доступны:

- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc
- Проверка состояния приложения: http://localhost:8000/health

Посмотреть состояние контейнеров:

```bash
docker compose ps
```

Посмотреть логи API:

```bash
docker compose logs -f api
```

## Возможности API

В приложении реализованы операции создания, получения, изменения и удаления данных для следующих ресурсов:

| Маршрут | Назначение |
|---|---|
| `/v1/users` | Пользователи |
| `/v1/projects` | Проекты |
| `/v1/tasks` | Задачи |
| `/v1/labels` | Метки |
| `/v1/comments` | Комментарии |

Для задач предусмотрена фильтрация по проекту и статусу:

```http
GET /v1/tasks?project_id=1&status=open
```

Для комментариев можно указать задачу:

```http
GET /v1/comments?task_id=1
```

## Логирование

В проекте используется стандартный модуль `logging` из Python.

Уровень логирования задаётся через переменную `LOG_LEVEL` в `.env`.

Используются пять уровней:

- `DEBUG` — отладочная информация.
- `INFO` — информация об успешных операциях.
- `WARNING` — предупреждения, например при обращении к отсутствующей записи.
- `ERROR` — ошибки при выполнении операций.
- `CRITICAL` — критические ошибки.

Для проверки всех уровней можно установить:

```env
LOG_LEVEL=DEBUG
```

После этого перезапустить API и выполнить запрос к демонстрационному эндпоинту `/logging-demo`.

Логи можно посмотреть командой:

```bash
docker compose logs -f api
```

## Тестирование

Для проверки API используются тесты на Pytest. Тесты работают с отдельной базой данных `taskflow_test`, чтобы не затрагивать основную базу проекта.

Запуск тестов внутри контейнера:

```bash
docker compose exec api pytest -v
```

Также тесты можно запустить локально после установки зависимостей:

```bash
pip install -r requirements.txt
pytest -v
```

## GitHub Actions

В репозитории настроен CI через GitHub Actions. При отправке изменений (`push`) и создании или обновлении Pull Request автоматически запускаются три проверки:

1. **Flake8** — проверка кода на отдельные ошибки Python.
2. **Ruff** — статический анализ кода.
3. **Pytest** — запуск автоматических тестов.

Результаты проверок доступны во вкладке Actions на GitHub.

## Остановка приложения

Остановить контейнеры, сохранив данные базы:

```bash
docker compose down
```

Остановить контейнеры и удалить данные базы:

```bash
docker compose down -v
```
