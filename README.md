## Описание

REST‑сервис для управления заявками на выплату средств.
Стек: Python 3.10+, Django 4.2+, DRF, Celery, Redis, PostgreSQL.

## Структура API

- **GET `/api/payouts/`**: список заявок
- **GET `/api/payouts/{id}/`**: получить заявку
- **POST `/api/payouts/`**: создать заявку
- **PATCH `/api/payouts/{id}/`**: частично обновить заявку (статус)
- **DELETE `/api/payouts/{id}/`**: удалить заявку
- **GET `/api/schema/`**: OpenAPI‑схема
- **GET `/api/docs/`**: Swagger UI

Модель заявки включает сумму, валюту, реквизиты получателя, статус, даты создания и обновления и опциональное описание.
При создании заявки запускается Celery‑задача, которая асинхронно обновляет её статус.

## Установка зависимостей

Рекомендуемый способ — через `poetry`:

```bash
pip install poetry
poetry install
```

Либо через `pip`:

```bash
python -m venv .venv
.venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

## Локальный запуск без Docker

1. **Переменные окружения**

- **POSTGRES_DB**: имя БД
- **POSTGRES_USER**: пользователь БД
- **POSTGRES_PASSWORD**: пароль БД
- **POSTGRES_HOST**: хост PostgreSQL
- **POSTGRES_PORT**: порт PostgreSQL
- **CELERY_BROKER_URL**: URL брокера (например, `redis://localhost:6379/0`)
- **CELERY_RESULT_BACKEND**: URL backend (обычно совпадает с брокером)

2. **Миграции**

```bash
make migrate
```

3. **Запуск приложения**

```bash
make run
```

4. **Запуск Celery worker**

```bash
make worker
```

## Запуск в Docker / Docker Compose

```bash
docker-compose build
docker-compose up
```

После старта:

- Django: `http://localhost:8000/`
- Swagger UI: `http://localhost:8000/api/docs/`
- OpenAPI схема: `http://localhost:8000/api/schema/`

Миграции применяются вручную:

```bash
docker-compose run --rm web python manage.py migrate
```

## Тесты

Запуск тестов:

```bash
make test
```

Запуск линтера:

```bash
make lint
```

## Описание деплоя в прод

- **Сервисы**:
  - **Django**: запущен за gunicorn/uvicorn в нескольких репликах за reverse‑proxy (например, nginx).
  - **PostgreSQL**: управляемый кластер (например, облачный RDS) с регулярными бэкапами.
  - **Redis или RabbitMQ**: брокер сообщений для Celery, развёрнутый отдельно от приложения.
  - **Celery worker**: один или несколько воркеров, масштабируемых горизонтально.
  - **Опционально Celery beat**: для периодических задач.

- **Запуск Django**:
  - Через WSGI/ASGI сервер (gunicorn/uvicorn) в Docker‑контейнере.
  - Конфигурация через переменные окружения.
  - Автоматические миграции при деплое или управляемые вручную пайплайном.

- **Запуск Celery**:
  - Отдельный контейнер/процесс `celery -A config worker -l info`.
  - Для высокой доступности используется несколько воркеров и надзор (systemd, Kubernetes, Docker Swarm и т.п.).

- **Подготовка окружения**:
  - Создать и настроить PostgreSQL и Redis/RabbitMQ.
  - Настроить секреты и переменные окружения (секретный ключ Django, креды БД, URL брокера).
  - Настроить CI/CD пайплайн, который:
    - собирает Docker‑образ;
    - прогоняет тесты и линтеры;
    - выкатывает новую версию в staging, затем в production.

## Пример сценария использования API

1. **Создать заявку** `POST /api/payouts/`:

```json
{
  "amount": "100.00",
  "currency": "RUB",
  "recipient_name": "Иван Иванов",
  "recipient_account": "40802810100000000001",
  "description": "Выплата по договору"
}
```

2. **Получить список заявок** `GET /api/payouts/`.

3. **Обновить статус вручную** `PATCH /api/payouts/{id}/`:

```json
{
  "status": "processing"
}
```

4. **Удалить заявку** `DELETE /api/payouts/{id}/`.



