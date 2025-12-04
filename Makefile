POETRY_RUN=poetry run
MANAGE=$(POETRY_RUN) python manage.py

run:
	$(MANAGE) runserver 0.0.0.0:8000

migrate:
	$(MANAGE) migrate

makemigrations:
	$(MANAGE) makemigrations

worker:
	$(POETRY_RUN) celery -A config worker -l info

test:
	$(POETRY_RUN) pytest

lint:
	$(POETRY_RUN) ruff check .

format:
	$(POETRY_RUN) ruff format .



