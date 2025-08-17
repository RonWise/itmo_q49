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

# Загрузка модели llama3:instruct если не загружена
echo "Проверка модели llama3:instruct..."
if ! curl -s http://localhost:11434/api/tags | grep -q "llama3:instruct"; then
    echo "Загрузка модели llama3:instruct..."
    /bin/ollama pull llama3:instruct
fi

# Запуск FastAPI сервиса
echo "Запуск Llama3 Service..."
python3 main.py
