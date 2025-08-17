#!/bin/bash

echo "🚀 Запуск Llama3 сервиса..."

# Переход в директорию сервиса
cd services/llama3_service

# Сборка и запуск контейнера
echo "📦 Сборка Docker образа..."
docker-compose build

echo "🔧 Запуск сервиса..."
docker-compose up -d

echo "⏳ Ожидание запуска сервиса..."
sleep 30

# Проверка здоровья сервиса
echo "🏥 Проверка здоровья сервиса..."
for i in {1..10}; do
    if curl -s http://localhost:8003/health > /dev/null; then
        echo "✅ Llama3 сервис успешно запущен!"
        echo "📊 API доступен по адресу: http://localhost:8003"
        echo "📚 Документация API: http://localhost:8003/docs"
        break
    else
        echo "⏳ Ожидание... ($i/10)"
        sleep 10
    fi
done

echo "🎉 Llama3 сервис готов к работе!"
