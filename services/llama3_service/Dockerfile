FROM ollama/ollama:latest

# Установка дополнительных инструментов
USER root
RUN apt-get update && apt-get install -y \
    curl \
    python3 \
    python3-pip \
    python3-venv \
    && rm -rf /var/lib/apt/lists/*

# Создание рабочей директории
WORKDIR /app

# Копирование файлов сервиса
COPY requirements.txt .
COPY main.py .
COPY scripts/ ./scripts/

# Установка зависимостей Python
RUN pip3 install -r requirements.txt

# Создание скрипта для запуска
COPY start.sh .
RUN chmod +x start.sh

# Возврат к пользователю ollama
USER ollama

# Экспорт портов
EXPOSE 11434 8003

# Запуск сервиса
CMD ["./start.sh"]
