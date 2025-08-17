#!/bin/bash

# Создание директории для логов
mkdir -p logs

# Запуск Ollama в фоновом режиме
echo "Запуск Ollama..."
/bin/ollama serve &
OLLAMA_PID=$!

# Ожидание запуска Ollama
echo "Ожидание запуска Ollama..."
for i in {1..30}; do
    if curl -s http://localhost:11434/api/tags > /dev/null; then
        echo "Ollama запущен успешно"
        break
    fi
    sleep 2
done

# Загрузка моделей из конфигурации
echo "Загрузка настроенных моделей..."
python3 scripts/init_models.py

# Запуск FastAPI сервиса
echo "Запуск Llama3 Service..."
python3 main.py
