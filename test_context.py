#!/usr/bin/env python3
"""
Тестовый скрипт для демонстрации контекста, передаваемого в Ollama
"""

import sys
import os
import json

# Добавляем путь к src в sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'bot/src'))

from ai_assistant import AIAssistant
from parser import ProgramParser

def test_context_formation():
    """Тестирование формирования контекста для Ollama"""
    print("🔍 АНАЛИЗ КОНТЕКСТА, ПЕРЕДАВАЕМОГО В OLLAMA\n")
    print("=" * 80)
    
    # Загружаем данные
    parser = ProgramParser()
    programs_data = parser.load_programs_data()
    
    if not programs_data:
        print("❌ Данные программ не найдены. Запускаем парсинг...")
        programs_data = parser.parse_all_programs()
        parser.save_programs_data(programs_data)
    
    ai_assistant = AIAssistant()
    
    # Тестовые сценарии
    test_cases = [
        {
            "question": "Сравни программы ИИ и AI Product",
            "background": "",
            "description": "Вопрос о сравнении программ без бэкграунда"
        },
        {
            "question": "Что лучше выбрать?",
            "background": "Бакалавр информатики, знаю Python, работаю с машинным обучением",
            "description": "Вопрос с техническим бэкграундом"
        },
        {
            "question": "Какие выборные дисциплины есть в AI?",
            "background": "Бакалавр математики, интересуюсь нейронными сетями",
            "description": "Вопрос о дисциплинах с бэкграундом"
        }
    ]
    
    for i, test_case in enumerate(test_cases, 1):
        print(f"\n📋 ТЕСТ {i}: {test_case['description']}")
        print("-" * 60)
        
        print(f"❓ Вопрос: {test_case['question']}")
        if test_case['background']:
            print(f"👤 Бэкграунд: {test_case['background']}")
        
        # Формируем контекст
        context = ai_assistant._format_programs_context(programs_data, test_case['background'])
        
        print(f"\n📤 КОНТЕКСТ, ПЕРЕДАВАЕМЫЙ В OLLAMA:")
        print("=" * 60)
        print(context)
        print("=" * 60)
        
        print(f"\n📊 СТАТИСТИКА КОНТЕКСТА:")
        print(f"• Длина контекста: {len(context)} символов")
        print(f"• Количество токенов (примерно): {len(context.split())} слов")
        
        # Показываем структуру данных
        print(f"\n📋 СТРУКТУРА ДАННЫХ ПРОГРАММ:")
        for program_key, program_data in programs_data.items():
            print(f"\n🎓 {program_data.get('title', program_key.upper())}:")
            print(f"  • Основные дисциплины: {len(program_data.get('subjects', []))} шт.")
            print(f"  • Выборные дисциплины: {len(program_data.get('elective_subjects', []))} шт.")
            print(f"  • Требования: {len(program_data.get('requirements', []))} шт.")
            print(f"  • Карьера: {len(program_data.get('career_prospects', []))} шт.")
        
        print("\n" + "=" * 80)
    
    # Демонстрация полного запроса к Ollama
    print("\n🚀 ПОЛНЫЙ ЗАПРОС К OLLAMA API")
    print("=" * 80)
    
    test_question = "Сравни программы ИИ и AI Product"
    test_background = "Бакалавр информатики, знаю Python"
    
    context = ai_assistant._format_programs_context(programs_data, test_background)
    
    # Формируем полный промпт для анализа программ
    full_prompt = f"""
Проанализируй следующую информацию о программах магистратуры ИТМО и дай рекомендации:

{test_question}

Дай структурированный ответ с рекомендациями.
"""
    
    print("📤 ПОЛНЫЙ ЗАПРОС:")
    print("-" * 40)
    print(f"URL: POST http://localhost:8003/analyze_programs")
    print(f"Content-Type: application/json")
    print(f"\nPayload:")
    
    payload = {
        "prompt": full_prompt,
        "model": "llama3:8b-instruct-q4_0",
        "context": context
    }
    
    print(json.dumps(payload, indent=2, ensure_ascii=False))
    
    print(f"\n📊 ИТОГОВАЯ СТАТИСТИКА:")
    print(f"• Длина промпта: {len(full_prompt)} символов")
    print(f"• Длина контекста: {len(context)} символов")
    print(f"• Общий размер запроса: {len(full_prompt) + len(context)} символов")
    print(f"• Примерное количество токенов: {(len(full_prompt) + len(context)) // 4}")

if __name__ == "__main__":
    test_context_formation()
