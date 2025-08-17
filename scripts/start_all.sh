#!/bin/bash

echo "🚀 Запуск всех сервисов ITMO чат-бота..."

# Проверка наличия Docker
if ! command -v docker &> /dev/null; then
    echo "❌ Docker не установлен!"
    exit 1
fi

if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose не установлен!"
    exit 1
fi

# Проверка переменных окружения
if [ -z "$TELEGRAM_TOKEN" ]; then
    echo "⚠️  TELEGRAM_TOKEN не установлен. Создайте файл .env"
    echo "Пример содержимого .env:"
    echo "TELEGRAM_TOKEN=your_telegram_bot_token"
    echo "OPENAI_API_KEY=your_openai_api_key"
fi

# Создание .env файла если не существует
if [ ! -f .env ]; then
    echo "📝 Создание .env файла..."
    cp env_example.txt .env
    echo "⚠️  Отредактируйте .env файл и добавьте TELEGRAM_TOKEN"
fi

# Сборка и запуск всех сервисов
echo "📦 Сборка Docker образов..."
docker-compose build

echo "🔧 Запуск сервисов..."
docker-compose up -d

echo "⏳ Ожидание запуска сервисов..."
sleep 60

# Проверка здоровья сервисов
echo "🏥 Проверка здоровья сервисов..."

# Проверка Llama3 сервиса
echo "🔍 Проверка Llama3 сервиса..."
if curl -s http://localhost:8003/health > /dev/null; then
    echo "✅ Llama3 сервис работает"
else
    echo "❌ Llama3 сервис не отвечает"
fi

# Проверка Telegram бота
echo "🔍 Проверка Telegram бота..."
if docker ps | grep -q itmo_telegram_bot; then
    echo "✅ Telegram бот запущен"
else
    echo "❌ Telegram бот не запущен"
fi

echo ""
echo "🎉 Все сервисы запущены!"
echo ""
echo "📊 Доступные сервисы:"
echo "• Llama3 API: http://localhost:8003"
echo "• Llama3 Docs: http://localhost:8003/docs"
echo "• Ollama API: http://localhost:11434"
echo ""
echo "📱 Telegram бот должен быть доступен"
echo "💡 Проверьте логи: docker-compose logs -f"
