.PHONY: all

alembic_path = config/alembic.ini

migration:
ifndef msg
	@echo "Ошибка: Укажите сообщение для миграции: make migration msg='описание'"
	@exit 1
else
	alembic -c $(alembic_path) revision --autogenerate -m "$(msg)"
endif

migration-up:
	alembic -c $(alembic_path) upgrade head

migration-down:
	alembic -c $(alembic_path) downgrade -1

lint:
	ruff check --fix & mypy

run:
	docker-compose -f deployment/docker-compose.yml up --build
