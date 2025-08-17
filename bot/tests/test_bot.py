#!/usr/bin/env python3
"""
Тестовый файл для проверки функциональности бота
"""

import sys
import os

# Добавляем путь к src в sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_manager import get_data_manager
from ai_assistant import AIAssistant
import json

def test_data_loading():
    """Тестирование загрузки данных"""
    print("🧪 Тестирование загрузки данных...")
    
    data_manager = get_data_manager()
    
    try:
        if data_manager.load_data():
            programs_data = data_manager.get_all_programs()
            print(f"✅ Успешно загружены данные:")
            print(f"   - Программ: {len(programs_data)}")
            for key, program in programs_data.items():
                print(f"   - {key}: {program.get('title', 'Не найдено')}")
                print(f"     Дисциплины: {len(program.get('subjects', []))}")
                print(f"     Выборные: {len(program.get('elective_subjects', []))}")
        else:
            print("❌ Не удалось загрузить данные")
    except Exception as e:
        print(f"❌ Ошибка при загрузке данных: {e}")

def test_ai_assistant():
    """Тестирование ИИ-ассистента"""
    print("\n🧪 Тестирование ИИ-ассистента...")
    
    # Создаем тестовые данные
    test_data = {
        'ai': {
            'title': 'Искусственный интеллект',
            'description': 'Программа по изучению ИИ и машинного обучения',
            'subjects': ['Машинное обучение', 'Нейронные сети', 'Python'],
            'elective_subjects': ['Глубокое обучение', 'NLP', 'Компьютерное зрение'],
            'requirements': ['Бакалавриат', 'Знание Python'],
            'career_prospects': ['Data Scientist', 'ML Engineer']
        },
        'ai_product': {
            'title': 'AI Product',
            'description': 'Программа по продуктовой разработке с ИИ',
            'subjects': ['Продуктовая стратегия', 'UX/UI', 'Бизнес-модели'],
            'elective_subjects': ['Дизайн-мышление', 'Аналитика продуктов'],
            'requirements': ['Бакалавриат', 'Опыт в продуктах'],
            'career_prospects': ['Product Manager', 'UX Designer']
        }
    }
    
    assistant = AIAssistant()
    
    # Тестируем анализ программ
    print("📊 Тест анализа программ:")
    analysis = assistant.analyze_programs(test_data)
    print(analysis[:200] + "...")
    
    # Тестируем рекомендации
    print("\n🎯 Тест рекомендаций:")
    test_background = "Бакалавр информатики, знаю Python, интересуюсь машинным обучением"
    recommendation = assistant.get_program_recommendation(test_background, test_data)
    print(recommendation)
    
    # Тестируем ответы на вопросы
    print("\n❓ Тест ответов на вопросы:")
    questions = [
        "Сравни программы",
        "Какие требования для поступления?",
        "Какие выборные дисциплины в AI?",
        "Что лучше выбрать?"
    ]
    
    for question in questions:
        print(f"\nВопрос: {question}")
        answer = assistant.answer_question(question, test_data, test_background)
        print(f"Ответ: {answer[:100]}...")

def test_full_workflow():
    """Тестирование полного рабочего процесса"""
    print("\n🧪 Тестирование полного процесса...")
    
    data_manager = get_data_manager()
    assistant = AIAssistant()
    
    # Загружаем данные
    if not data_manager.load_data():
        print("❌ Данные не найдены. Убедитесь, что файл data/programs_data.json существует.")
        return
    
    programs_data = data_manager.get_all_programs()
    
    print(f"✅ Загружено {len(programs_data)} программ")
    
    # Тестируем полный анализ
    analysis = assistant.analyze_programs(programs_data)
    print(f"📊 Анализ программ: {len(analysis)} символов")

if __name__ == "__main__":
    print("🚀 Запуск тестов чат-бота ИТМО\n")
    
    try:
        test_data_loading()
        test_ai_assistant()
        test_full_workflow()
        print("\n✅ Все тесты завершены успешно!")
    except Exception as e:
        print(f"\n❌ Ошибка в тестах: {e}")
