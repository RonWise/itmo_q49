# ITMO Chat Bot Makefile
# Управление проектом чат-бота для помощи абитуриентам ИТМО

.PHONY: help install test demo build up down logs clean restart status health

# Переменные
PROJECT_NAME = itmo-chat-bot
DOCKER_COMPOSE = docker-compose
PYTHON = python3
PIP = pip3

# Цвета для вывода
GREEN = \033[0;32m
YELLOW = \033[1;33m
RED = \033[0;31m
BLUE = \033[0;34m
NC = \033[0m # No Color

# Читабельные цвета для вывода
GREEN_TEXT = $(GREEN)
YELLOW_TEXT = $(YELLOW)
RED_TEXT = $(RED)
BLUE_TEXT = $(BLUE)
RESET_TEXT = $(NC)

help: ## Показать справку по командам
	@echo -e "$(BLUE_TEXT)ITMO Chat Bot - Управление проектом$(RESET_TEXT)"
	@echo -e ""
	@echo -e "$(GREEN_TEXT)Доступные команды:$(RESET_TEXT)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW_TEXT)%-20s$(RESET_TEXT) %s\n", $$1, $$2}'
	@echo -e ""
	@echo -e "$(GREEN_TEXT)Примеры использования:$(RESET_TEXT)"
	@echo -e "  make install    # Установка зависимостей"
	@echo -e "  make up         # Запуск всех сервисов"
	@echo -e "  make test       # Запуск тестов"
	@echo -e "  make demo       # Демонстрация возможностей"

install: ## Установка зависимостей
	@echo -e "$(BLUE_TEXT)Установка зависимостей...$(RESET_TEXT)"
	@cd bot && $(PIP) install -r requirements.txt
	@echo -e "$(GREEN_TEXT)Зависимости установлены!$(RESET_TEXT)"

install-dev: ## Установка зависимостей для разработки
	@echo -e "$(BLUE_TEXT)Установка зависимостей для разработки...$(RESET_TEXT)"
	@cd bot && $(PIP) install -r requirements.txt
	@cd services/llama3_service && $(PIP) install -r requirements.txt
	@echo -e "$(GREEN_TEXT)Зависимости для разработки установлены!$(RESET_TEXT)"

test: ## Запуск тестов
	@echo -e "$(BLUE_TEXT)Запуск тестов...$(RESET_TEXT)"
	@cd bot && $(PYTHON) tests/test_bot.py
	@echo -e "$(GREEN_TEXT)Тесты завершены!$(RESET_TEXT)"

test-llama3: ## Тестирование Llama3 клиента
	@echo -e "$(BLUE_TEXT)Тестирование Llama3 клиента...$(RESET_TEXT)"
	@cd bot && $(PYTHON) tests/test_llama3_client.py
	@echo -e "$(GREEN_TEXT)Тест Llama3 завершен!$(RESET_TEXT)"

test-dialogue: ## Тестирование диалога с историей
	@echo -e "$(BLUE_TEXT)Тестирование диалога с историей...$(RESET_TEXT)"
	@curl -X POST http://localhost:8003/analyze_programs -H "Content-Type: application/json" -d '{"prompt": "Расскажи о программе Искусственный интеллект", "user_background": "Студент", "conversation_history": []}' | python3 -m json.tool
	@echo -e "$(GREEN_TEXT)Тест диалога завершен!$(RESET_TEXT)"



demo: ## Демонстрация возможностей
	@echo -e "$(BLUE_TEXT)Демонстрация возможностей бота...$(RESET_TEXT)"
	@cd bot && $(PYTHON) demo.py
	@echo -e "$(GREEN_TEXT)Демонстрация завершена!$(RESET_TEXT)"

parse: ## Парсинг данных с сайтов ИТМО
	@echo -e "$(BLUE_TEXT)Парсинг данных с сайтов ИТМО...$(RESET_TEXT)"
	@./scripts/update_programs_data.sh
	@echo -e "$(GREEN_TEXT)Парсинг завершен!$(RESET_TEXT)"



data-status: ## Проверка статуса данных
	@echo -e "$(BLUE_TEXT)Проверка статуса данных...$(RESET_TEXT)"
	@$(PYTHON) scripts/check_data_status.py

build: ## Сборка Docker образов
	@echo -e "$(BLUE_TEXT)Сборка Docker образов...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) build
	@echo -e "$(GREEN_TEXT)Docker образы собраны!$(RESET_TEXT)"

build-no-cache: ## Сборка Docker образов без кэша
	@echo -e "$(BLUE_TEXT)Сборка Docker образов без кэша...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) build --no-cache
	@echo -e "$(GREEN_TEXT)Docker образы собраны без кэша!$(RESET_TEXT)"

build-parallel: ## Сборка Docker образов параллельно
	@echo -e "$(BLUE_TEXT)Сборка Docker образов параллельно...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) build --parallel
	@echo -e "$(GREEN_TEXT)Docker образы собраны параллельно!$(RESET_TEXT)"

up: ## Запуск всех сервисов
	@echo -e "$(BLUE_TEXT)Запуск всех сервисов...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) up -d
	@echo -e "$(GREEN_TEXT)Сервисы запущены!$(RESET_TEXT)"
	@echo -e "$(YELLOW_TEXT)Ожидание запуска...$(RESET_TEXT)"
	@sleep 30
	@make status

up-ollama: ## Запуск только Ollama сервиса
	@echo -e "$(BLUE_TEXT)Запуск Ollama сервиса...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) up -d ollama
	@echo -e "$(GREEN_TEXT)Ollama сервис запущен!$(RESET_TEXT)"

up-llama3: ## Запуск только Llama3 сервиса
	@echo -e "$(BLUE_TEXT)Запуск Llama3 сервиса...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) up -d llama3_service
	@echo -e "$(GREEN_TEXT)Llama3 сервис запущен!$(RESET_TEXT)"

down: ## Остановка всех сервисов
	@echo -e "$(BLUE_TEXT)Остановка всех сервисов...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) down
	@echo -e "$(GREEN_TEXT)Сервисы остановлены!$(RESET_TEXT)"

down-ollama: ## Остановка Ollama сервиса
	@echo -e "$(BLUE_TEXT)Остановка Ollama сервиса...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) stop ollama
	@echo -e "$(GREEN_TEXT)Ollama сервис остановлен!$(RESET_TEXT)"

down-llama3: ## Остановка Llama3 сервиса
	@echo -e "$(BLUE_TEXT)Остановка Llama3 сервиса...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) stop llama3_service
	@echo -e "$(GREEN_TEXT)Llama3 сервис остановлен!$(RESET_TEXT)"

restart: ## Перезапуск всех сервисов
	@echo -e "$(BLUE_TEXT)Перезапуск всех сервисов...$(RESET_TEXT)"
	@make down
	@make up
	@echo -e "$(GREEN_TEXT)Сервисы перезапущены!$(RESET_TEXT)"

restart-ollama: ## Перезапуск Ollama сервиса
	@echo -e "$(BLUE_TEXT)Перезапуск Ollama сервиса...$(RESET_TEXT)"
	@make down-ollama
	@make up-ollama
	@echo -e "$(GREEN_TEXT)Ollama сервис перезапущен!$(RESET_TEXT)"

restart-llama3: ## Перезапуск Llama3 сервиса
	@echo -e "$(BLUE_TEXT)Перезапуск Llama3 сервиса...$(RESET_TEXT)"
	@make down-llama3
	@make up-llama3
	@echo -e "$(GREEN_TEXT)Llama3 сервис перезапущен!$(RESET_TEXT)"

status: ## Статус сервисов
	@echo -e "$(BLUE_TEXT)Статус сервисов:$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) ps
	@echo -e ""
	@echo -e "$(BLUE_TEXT)Использование ресурсов:$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) top

health: ## Проверка здоровья сервисов
	@echo -e "$(BLUE_TEXT)Проверка здоровья сервисов...$(RESET_TEXT)"
	@echo -e "$(YELLOW_TEXT)Ollama сервис:$(RESET_TEXT)"
	@curl -s http://localhost:11434/api/tags >/dev/null && echo "$(GREEN_TEXT)Ollama сервис работает$(RESET_TEXT)" || echo "$(RED_TEXT)Ollama сервис недоступен$(RESET_TEXT)"
	@echo -e ""
	@echo -e "$(YELLOW_TEXT)Llama3 сервис:$(RESET_TEXT)"
	@curl -s http://localhost:8003/health | python3 -m json.tool 2>/dev/null || echo "$(RED_TEXT)Llama3 сервис недоступен$(RESET_TEXT)"
	@echo -e ""
	@echo -e "$(YELLOW_TEXT)Telegram бот:$(RESET_TEXT)"
	@docker ps | grep itmo_telegram_bot >/dev/null && echo "$(GREEN_TEXT)Telegram бот запущен$(RESET_TEXT)" || echo "$(RED_TEXT)Telegram бот не запущен$(RESET_TEXT)"

logs: ## Просмотр логов всех сервисов
	@echo -e "$(BLUE_TEXT)Логи всех сервисов:$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) logs -f

logs-ollama: ## Просмотр логов Ollama сервиса
	@echo -e "$(BLUE_TEXT)Логи Ollama сервиса:$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) logs -f ollama

logs-llama3: ## Просмотр логов Llama3 сервиса
	@echo -e "$(BLUE_TEXT)Логи Llama3 сервиса:$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) logs -f llama3_service

logs-bot: ## Просмотр логов Telegram бота
	@echo -e "$(BLUE_TEXT)Логи Telegram бота:$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) logs -f telegram_bot

clean: ## Очистка Docker ресурсов
	@echo -e "$(BLUE_TEXT)Очистка Docker ресурсов...$(RESET_TEXT)"
	@$(DOCKER_COMPOSE) down --volumes --remove-orphans
	@docker system prune -f
	@echo -e "$(GREEN_TEXT)Очистка завершена!$(RESET_TEXT)"

clean-cache: ## Очистка Docker кэша
	@echo -e "$(BLUE_TEXT)Очистка Docker кэша...$(RESET_TEXT)"
	@docker builder prune -f
	@echo -e "$(GREEN_TEXT)Кэш Docker очищен!$(RESET_TEXT)"

clean-images: ## Очистка Docker образов
	@echo -e "$(BLUE_TEXT)Очистка Docker образов...$(RESET_TEXT)"
	@docker image prune -f
	@echo -e "$(GREEN_TEXT)Образы Docker очищены!$(RESET_TEXT)"

clean-all: ## Полная очистка (включая образы)
	@echo -e "$(RED_TEXT)ВНИМАНИЕ: Это удалит все Docker образы проекта!$(RESET_TEXT)"
	@read -p "Продолжить? (y/N): " confirm && [ "$$confirm" = "y" ] || exit 1
	@make clean
	@docker rmi itmo-llama3-service:latest itmo-telegram-bot:latest 2>/dev/null || true
	@echo -e "$(GREEN_TEXT)Полная очистка завершена!$(RESET_TEXT)"

setup: ## Первоначальная настройка проекта
	@echo -e "$(BLUE_TEXT)Первоначальная настройка проекта...$(RESET_TEXT)"
	@if [ ! -f .env ]; then \
		echo "$(YELLOW_TEXT)Создание .env файла из env_sample...$(RESET_TEXT)"; \
		cp env_sample .env; \
		echo "$(RED_TEXT)ВАЖНО: Отредактируйте .env файл и добавьте TELEGRAM_TOKEN!$(RESET_TEXT)"; \
		echo "$(YELLOW_TEXT)Файл .env создан и добавлен в .gitignore$(RESET_TEXT)"; \
	else \
		echo "$(GREEN_TEXT)Файл .env уже существует$(RESET_TEXT)"; \
	fi
	@make install-dev
	@echo -e "$(GREEN_TEXT)Настройка завершена!$(RESET_TEXT)"

dev: ## Запуск в режиме разработки (локально)
	@echo -e "$(BLUE_TEXT)Запуск в режиме разработки...$(RESET_TEXT)"
	@cd bot && $(PYTHON) main.py

dev-llama3: ## Запуск Llama3 сервиса локально
	@echo -e "$(BLUE_TEXT)Запуск Llama3 сервиса локально...$(RESET_TEXT)"
	@cd services/llama3_service && $(PYTHON) main.py

pull-models: ## Загрузка моделей для Ollama
	@echo -e "$(BLUE_TEXT)Загрузка моделей для Ollama...$(RESET_TEXT)"
	@docker run --rm -v ollama_models:/root/.ollama ollama/ollama:latest ollama pull llama3:instruct
	@echo -e "$(GREEN_TEXT)Модели загружены!$(RESET_TEXT)"

# Команды для быстрого доступа
start: up ## Алиас для up
stop: down ## Алиас для down
dev-start: dev ## Алиас для dev
dev-llama3-start: dev-llama3 ## Алиас для dev-llama3

# Информационные команды
info: ## Информация о проекте
	@echo -e "$(BLUE_TEXT)ITMO Chat Bot - Информация о проекте$(RESET_TEXT)"
	@echo -e ""
	@echo -e "$(GREEN_TEXT)Структура проекта:$(RESET_TEXT)"
	@echo -e "  bot/                    # Telegram-бот"
	@echo -e "  services/llama3_service/ # Llama3 сервис"
	@echo -e "  scripts/                # Скрипты управления"
	@echo -e ""
	@echo -e "$(GREEN_TEXT)Порты:$(RESET_TEXT)"
	@echo -e "  8003 - Llama3 API"
	@echo -e "  11434 - Ollama API"
	@echo -e "  8080 - Telegram Bot (если запущен)"
	@echo -e ""
	@echo -e "$(GREEN_TEXT)Полезные команды:$(RESET_TEXT)"
	@echo -e "  make help              # Справка"
	@echo -e "  make setup             # Первоначальная настройка"
	@echo -e "  make up                # Запуск всех сервисов"
	@echo -e "  make health            # Проверка здоровья"

# Команды для CI/CD
ci-test: ## Запуск тестов для CI/CD
	@make test
	@make test-llama3

ci-build: ## Сборка для CI/CD
	@make build

ci-deploy: ## Деплой для CI/CD
	@make down
	@make build
	@make up
	@make health
