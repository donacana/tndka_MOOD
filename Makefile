.PHONY: up down reset logs validate

up:
	@test -f .env || cp .env.example .env
	docker compose up --build -d

down:
	docker compose down

reset:
	docker compose down -v --remove-orphans

logs:
	docker compose logs -f

validate:
	python scripts/validate_project.py
