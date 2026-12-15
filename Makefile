# Makefile
.PHONY: run install clean check-env migrate-rev migrate-up migrate-down migrate-status migrate-history

# Menjalankan server development dengan uvicorn
run:
	uvicorn app.main:app --reload --port 8001

# Install dependencies dari pyproject.toml
install:
	uv sync

# Membersihkan file cache sisa python
clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type f -name "*.pyc" -delete

# Alembic Migrate
MSG ?= update schema

check-env:
	@test -f .env || { echo "Error: .env file not found. Copy .env.example to .env and configure it."; exit 1; }

migrate-rev: check-env
	alembic revision --autogenerate -m "$(MSG)"

migrate-up: check-env
	alembic upgrade head

migrate-down: check-env
	alembic downgrade -1

migrate-status: check-env
	alembic current

migrate-history: check-env
	alembic history