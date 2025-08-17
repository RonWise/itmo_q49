#!/bin/bash

# Скрипт для обновления данных о магистерских программах ИТМО
# Запускается отдельно от основных сервисов

set -e

echo "🔄 Запуск обновления данных о программах ИТМО..."

# Переходим в корневую директорию проекта
cd "$(dirname "$0")/.."

# Проверяем наличие Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установите Python3 для продолжения."
    exit 1
fi

# Проверяем наличие conda окружения mlops
if command -v conda &> /dev/null; then
    echo "🐍 Активация conda окружения mlops..."
    source $(conda info --base)/etc/profile.d/conda.sh
    conda activate mlops
else
    echo "⚠️  Conda не найден, используем системный Python"
fi

# Проверяем зависимости
echo "📦 Проверка зависимостей..."
python3 -c "import requests, bs4, json" 2>/dev/null || {
    echo "❌ Необходимые зависимости не установлены. Установите: pip install requests beautifulsoup4"
    exit 1
}

# Создаем резервную копию существующих данных
if [ -f "data/programs_data.json" ]; then
    echo "💾 Создание резервной копии..."
    cp data/programs_data.json data/programs_data.json.backup.$(date +%Y%m%d_%H%M%S)
fi

# Запускаем парсинг
echo "🌐 Запуск парсинга сайта ИТМО..."
python3 parse_programs.py

# Проверяем результат
if [ -f "data/programs_data.json" ]; then
    echo "✅ Данные успешно обновлены!"
    
    # Показываем статистику
    echo "📊 Статистика обновленных данных:"
    python3 -c "
import json
try:
    with open('data/programs_data.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    programs = {k: v for k, v in data.items() if k != 'metadata'}
    total_subjects = sum(len(prog.get('subjects', [])) for prog in programs.values())
    total_careers = sum(len(prog.get('career_prospects', [])) for prog in programs.values())
    
    print(f'   Программ: {len(programs)}')
    print(f'   Дисциплин: {total_subjects}')
    print(f'   Карьерных позиций: {total_careers}')
    
    if 'metadata' in data:
        print(f'   Время обновления: {data[\"metadata\"].get(\"parsed_at\", \"неизвестно\")}')
        
except Exception as e:
    print(f'   Ошибка при чтении статистики: {e}')
"
else
    echo "❌ Ошибка: файл с данными не создан"
    exit 1
fi

echo "🎉 Обновление данных завершено!"
