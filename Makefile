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

help: ## Показать справку по командам
	@echo "$(BLUE)ITMO Chat Bot - Управление проектом$(NC)"
	@echo ""
	@echo "$(GREEN)Доступные команды:$(NC)"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  $(YELLOW)%-20s$(NC) %s\n", $$1, $$2}'
	@echo ""
	@echo "$(GREEN)Примеры использования:$(NC)"
	@echo "  make install    # Установка зависимостей"
	@echo "  make up         # Запуск всех сервисов"
	@echo "  make test       # Запуск тестов"
	@echo "  make demo       # Демонстрация возможностей"

install: ## Установка зависимостей
	@echo "$(BLUE)Установка зависимостей...$(NC)"
	@cd bot && $(PIP) install -r requirements.txt
	@echo "$(GREEN)Зависимости установлены!$(NC)"

install-dev: ## Установка зависимостей для разработки
	@echo "$(BLUE)Установка зависимостей для разработки...$(NC)"
	@cd bot && $(PIP) install -r requirements.txt
	@cd services/llama3_service && $(PIP) install -r requirements.txt
	@echo "$(GREEN)Зависимости для разработки установлены!$(NC)"

test: ## Запуск тестов
	@echo "$(BLUE)Запуск тестов...$(NC)"
	@cd bot && $(PYTHON) tests/test_bot.py
	@echo "$(GREEN)Тесты завершены!$(NC)"

test-llama3: ## Тестирование Llama3 клиента
	@echo "$(BLUE)Тестирование Llama3 клиента...$(NC)"
	@cd bot && $(PYTHON) tests/test_llama3_client.py
	@echo "$(GREEN)Тест Llama3 завершен!$(NC)"

demo: ## Демонстрация возможностей
	@echo "$(BLUE)Демонстрация возможностей бота...$(NC)"
	@cd bot && $(PYTHON) demo.py
	@echo "$(GREEN)Демонстрация завершена!$(NC)"

parse: ## Парсинг данных с сайтов
	@echo "$(BLUE)Парсинг данных с сайтов ИТМО...$(NC)"
	@cd bot && $(PYTHON) main.py --parse-only
	@echo "$(GREEN)Парсинг завершен!$(NC)"

build: ## Сборка Docker образов
	@echo "$(BLUE)Сборка Docker образов...$(NC)"
	@$(DOCKER_COMPOSE) build
	@echo "$(GREEN)Docker образы собраны!$(NC)"

build-no-cache: ## Сборка Docker образов без кэша
	@echo "$(BLUE)Сборка Docker образов без кэша...$(NC)"
	@$(DOCKER_COMPOSE) build --no-cache
	@echo "$(GREEN)Docker образы собраны без кэша!$(NC)"

build-parallel: ## Сборка Docker образов параллельно
	@echo "$(BLUE)Сборка Docker образов параллельно...$(NC)"
	@$(DOCKER_COMPOSE) build --parallel
	@echo "$(GREEN)Docker образы собраны параллельно!$(NC)"

up: ## Запуск всех сервисов
	@echo "$(BLUE)Запуск всех сервисов...$(NC)"
	@$(DOCKER_COMPOSE) up -d
	@echo "$(GREEN)Сервисы запущены!$(NC)"
	@echo "$(YELLOW)Ожидание запуска...$(NC)"
	@sleep 30
	@make status

up-ollama: ## Запуск только Ollama сервиса
	@echo "$(BLUE)Запуск Ollama сервиса...$(NC)"
	@$(DOCKER_COMPOSE) up -d ollama
	@echo "$(GREEN)Ollama сервис запущен!$(NC)"

up-llama3: ## Запуск только Llama3 сервиса
	@echo "$(BLUE)Запуск Llama3 сервиса...$(NC)"
	@$(DOCKER_COMPOSE) up -d llama3_service
	@echo "$(GREEN)Llama3 сервис запущен!$(NC)"

down: ## Остановка всех сервисов
	@echo "$(BLUE)Остановка всех сервисов...$(NC)"
	@$(DOCKER_COMPOSE) down
	@echo "$(GREEN)Сервисы остановлены!$(NC)"

down-ollama: ## Остановка Ollama сервиса
	@echo "$(BLUE)Остановка Ollama сервиса...$(NC)"
	@$(DOCKER_COMPOSE) stop ollama
	@echo "$(GREEN)Ollama сервис остановлен!$(NC)"

down-llama3: ## Остановка Llama3 сервиса
	@echo "$(BLUE)Остановка Llama3 сервиса...$(NC)"
	@$(DOCKER_COMPOSE) stop llama3_service
	@echo "$(GREEN)Llama3 сервис остановлен!$(NC)"

restart: ## Перезапуск всех сервисов
	@echo "$(BLUE)Перезапуск всех сервисов...$(NC)"
	@make down
	@make up
	@echo "$(GREEN)Сервисы перезапущены!$(NC)"

restart-ollama: ## Перезапуск Ollama сервиса
	@echo "$(BLUE)Перезапуск Ollama сервиса...$(NC)"
	@make down-ollama
	@make up-ollama
	@echo "$(GREEN)Ollama сервис перезапущен!$(NC)"

restart-llama3: ## Перезапуск Llama3 сервиса
	@echo "$(BLUE)Перезапуск Llama3 сервиса...$(NC)"
	@make down-llama3
	@make up-llama3
	@echo "$(GREEN)Llama3 сервис перезапущен!$(NC)"

status: ## Статус сервисов
	@echo "$(BLUE)Статус сервисов:$(NC)"
	@$(DOCKER_COMPOSE) ps
	@echo ""
	@echo "$(BLUE)Использование ресурсов:$(NC)"
	@$(DOCKER_COMPOSE) top

health: ## Проверка здоровья сервисов
	@echo "$(BLUE)Проверка здоровья сервисов...$(NC)"
	@echo "$(YELLOW)Ollama сервис:$(NC)"
	@curl -s http://localhost:11434/api/tags >/dev/null && echo "$(GREEN)Ollama сервис работает$(NC)" || echo "$(RED)Ollama сервис недоступен$(NC)"
	@echo ""
	@echo "$(YELLOW)Llama3 сервис:$(NC)"
	@curl -s http://localhost:8003/health | python3 -m json.tool 2>/dev/null || echo "$(RED)Llama3 сервис недоступен$(NC)"
	@echo ""
	@echo "$(YELLOW)Telegram бот:$(NC)"
	@docker ps | grep itmo_telegram_bot >/dev/null && echo "$(GREEN)Telegram бот запущен$(NC)" || echo "$(RED)Telegram бот не запущен$(NC)"

logs: ## Просмотр логов всех сервисов
	@echo "$(BLUE)Логи всех сервисов:$(NC)"
	@$(DOCKER_COMPOSE) logs -f

logs-ollama: ## Просмотр логов Ollama сервиса
	@echo "$(BLUE)Логи Ollama сервиса:$(NC)"
	@$(DOCKER_COMPOSE) logs -f ollama

logs-llama3: ## Просмотр логов Llama3 сервиса
	@echo "$(BLUE)Логи Llama3 сервиса:$(NC)"
	@$(DOCKER_COMPOSE) logs -f llama3_service

logs-bot: ## Просмотр логов Telegram бота
	@echo "$(BLUE)Логи Telegram бота:$(NC)"
	@$(DOCKER_COMPOSE) logs -f telegram_bot

clean: ## Очистка Docker ресурсов
	@echo "$(BLUE)Очистка Docker ресурсов...$(NC)"
	@$(DOCKER_COMPOSE) down --volumes --remove-orphans
	@docker system prune -f
	@echo "$(GREEN)Очистка завершена!$(NC)"

clean-cache: ## Очистка Docker кэша
	@echo "$(BLUE)Очистка Docker кэша...$(NC)"
	@docker builder prune -f
	@echo "$(GREEN)Кэш Docker очищен!$(NC)"

clean-images: ## Очистка Docker образов
	@echo "$(BLUE)Очистка Docker образов...$(NC)"
	@docker image prune -f
	@echo "$(GREEN)Образы Docker очищены!$(NC)"

clean-all: ## Полная очистка (включая образы)
	@echo "$(RED)ВНИМАНИЕ: Это удалит все Docker образы проекта!$(NC)"
	@read -p "Продолжить? (y/N): " confirm && [ "$$confirm" = "y" ] || exit 1
	@make clean
	@docker rmi itmo-llama3-service:latest itmo-telegram-bot:latest 2>/dev/null || true
	@echo "$(GREEN)Полная очистка завершена!$(NC)"

setup: ## Первоначальная настройка проекта
	@echo "$(BLUE)Первоначальная настройка проекта...$(NC)"
	@if [ ! -f .env ]; then \
		echo "$(YELLOW)Создание .env файла из env_sample...$(NC)"; \
		cp env_sample .env; \
		echo "$(RED)ВАЖНО: Отредактируйте .env файл и добавьте TELEGRAM_TOKEN!$(NC)"; \
		echo "$(YELLOW)Файл .env создан и добавлен в .gitignore$(NC)"; \
	else \
		echo "$(GREEN)Файл .env уже существует$(NC)"; \
	fi
	@make install-dev
	@echo "$(GREEN)Настройка завершена!$(NC)"

dev: ## Запуск в режиме разработки (локально)
	@echo "$(BLUE)Запуск в режиме разработки...$(NC)"
	@cd bot && $(PYTHON) main.py

dev-llama3: ## Запуск Llama3 сервиса локально
	@echo "$(BLUE)Запуск Llama3 сервиса локально...$(NC)"
	@cd services/llama3_service && $(PYTHON) main.py

pull-models: ## Загрузка моделей для Ollama
	@echo "$(BLUE)Загрузка моделей для Ollama...$(NC)"
	@docker run --rm -v ollama_models:/root/.ollama ollama/ollama:latest ollama pull llama3:instruct
	@echo "$(GREEN)Модели загружены!$(NC)"

# Команды для быстрого доступа
start: up ## Алиас для up
stop: down ## Алиас для down
dev-start: dev ## Алиас для dev
dev-llama3-start: dev-llama3 ## Алиас для dev-llama3

# Информационные команды
info: ## Информация о проекте
	@echo "$(BLUE)ITMO Chat Bot - Информация о проекте$(NC)"
	@echo ""
	@echo "$(GREEN)Структура проекта:$(NC)"
	@echo "  bot/                    # Telegram-бот"
	@echo "  services/llama3_service/ # Llama3 сервис"
	@echo "  scripts/                # Скрипты управления"
	@echo ""
	@echo "$(GREEN)Порты:$(NC)"
	@echo "  8003 - Llama3 API"
	@echo "  11434 - Ollama API"
	@echo "  8080 - Telegram Bot (если запущен)"
	@echo ""
	@echo "$(GREEN)Полезные команды:$(NC)"
	@echo "  make help              # Справка"
	@echo "  make setup             # Первоначальная настройка"
	@echo "  make up                # Запуск всех сервисов"
	@echo "  make health            # Проверка здоровья"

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
