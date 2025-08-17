# Используем BuildKit для лучшего кэширования
# syntax=docker/dockerfile:1.4

FROM python:3.11-slim as base

# Устанавливаем системные зависимости
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Создаем пользователя для безопасности
RUN useradd --create-home --shell /bin/bash app

# Устанавливаем рабочую директорию
WORKDIR /app

# Копируем только requirements.txt сначала для лучшего кэширования
COPY requirements.txt .

# Устанавливаем Python зависимости с кэшированием
RUN --mount=type=cache,target=/root/.cache/pip \
    pip install --no-cache-dir -r requirements.txt

# ===== DEVELOPMENT STAGE =====
FROM base as development

# В development режиме код монтируется как volume
# Поэтому просто копируем минимальные файлы
COPY . .

# Создаем директорию для логов
RUN mkdir -p /app/logs

# Меняем владельца файлов
RUN chown -R app:app /app
USER app

# Открываем порт
EXPOSE 8003

# Запускаем приложение в development режиме
CMD ["python3", "main.py"]

# ===== PRODUCTION STAGE =====
FROM base as production

# Копируем код приложения
COPY . .

# Меняем владельца файлов
RUN chown -R app:app /app
USER app

# Открываем порт
EXPOSE 8003

# Запускаем приложение в production режиме
CMD ["python3", "main.py"]
