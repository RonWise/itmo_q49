#!/usr/bin/env python3
"""
Демонстрационный скрипт для показа возможностей чат-бота ИТМО
"""

import sys
import os

# Добавляем путь к src в sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from ai_assistant import AIAssistant
from parser import ProgramParser
import json

def demo_bot_capabilities():
    """Демонстрация возможностей бота"""
    print("🤖 ДЕМОНСТРАЦИЯ ЧАТ-БОТА ИТМО\n")
    print("=" * 60)
    
    # Загружаем данные
    parser = ProgramParser()
    programs_data = parser.load_programs_data()
    
    if not programs_data:
        print("❌ Данные программ не найдены. Запускаем парсинг...")
        programs_data = parser.parse_all_programs()
        parser.save_programs_data(programs_data)
    
    ai_assistant = AIAssistant()
    
    # Демонстрационные сценарии
    scenarios = [
        {
            "name": "Сравнение программ",
            "question": "Сравни программы ИИ и AI Product",
            "background": ""
        },
        {
            "name": "Рекомендация для технического бэкграунда",
            "question": "Что лучше выбрать?",
            "background": "Бакалавр информатики, знаю Python, работаю с машинным обучением, интересуюсь нейронными сетями"
        },
        {
            "name": "Рекомендация для продуктового бэкграунда",
            "question": "Что лучше выбрать?",
            "background": "Бакалавр экономики, работаю в стартапе, занимаюсь UX/UI дизайном, интересуюсь продуктовой разработкой"
        },
        {
            "name": "Выборные дисциплины AI",
            "question": "Какие выборные дисциплины есть в программе Искусственный интеллект?",
            "background": "Бакалавр математики, знаю Python"
        },
        {
            "name": "Требования для поступления",
            "question": "Какие требования для поступления в магистратуру?",
            "background": ""
        },
        {
            "name": "Карьерные перспективы",
            "question": "Какие карьерные перспективы после выпуска?",
            "background": ""
        }
    ]
    
    for i, scenario in enumerate(scenarios, 1):
        print(f"\n📋 Сценарий {i}: {scenario['name']}")
        print("-" * 40)
        
        if scenario['background']:
            print(f"👤 Бэкграунд: {scenario['background']}")
        
        print(f"❓ Вопрос: {scenario['question']}")
        print("\n🤖 Ответ бота:")
        
        response = ai_assistant.answer_question(
            scenario['question'], 
            programs_data, 
            scenario['background']
        )
        
        # Выводим ответ с ограничением длины
        if len(response) > 300:
            print(response[:300] + "...")
        else:
            print(response)
        
        print("\n" + "=" * 60)
    
    # Демонстрация анализа программ
    print("\n📊 ДЕТАЛЬНЫЙ АНАЛИЗ ПРОГРАММ")
    print("=" * 60)
    
    analysis = ai_assistant.analyze_programs(programs_data)
    print(analysis)
    
    print("\n✅ Демонстрация завершена!")
    print("\n💡 Для запуска Telegram-бота используйте:")
    print("   python main.py --bot-only")
    print("\n💡 Для обновления данных используйте:")
    print("   python main.py --parse-only")

if __name__ == "__main__":
    demo_bot_capabilities()
