.PHONY: sync notebook notebook-run run lint typecheck check clean clean-pycache docker-build docker-run compose-up compose-down

NOTEBOOK := notebooks/overall_project.ipynb
IMAGE := iris-pipeline

sync:
	uv sync

notebook:
	uv sync --group notebook
	uv run euporie-notebook $(NOTEBOOK)

notebook-run:
	uv sync --group notebook
	uv run euporie-preview --run --no-save $(NOTEBOOK)

run: sync
	uv run python src/main.py

lint: sync
	uv run ruff check .

typecheck: sync
	uv run mypy src

check: lint typecheck

docker-build:
	docker build -t $(IMAGE) .

docker-run:
	docker run --rm --name iris-run $(IMAGE)

compose-up:
	docker compose up --build

compose-down:
	docker compose down --rmi all

clean-pycache:
	find . -type d -name "__pycache__" -not -path "./.venv/*" -exec rm -rf {} +
	find . -type f -name "*.pyc" -not -path "./.venv/*" -delete

clean: clean-pycache
	rm -rf notebooks/models data models
