#!/usr/bin/env python3
"""
Тестовый файл для проверки функциональности бота
"""

import sys
import os

# Добавляем путь к src в sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from parser import ProgramParser
from ai_assistant import AIAssistant
import json

def test_parser():
    """Тестирование парсера"""
    print("🧪 Тестирование парсера...")
    
    parser = ProgramParser()
    
    # Тестируем парсинг одной программы
    test_url = "https://abit.itmo.ru/program/master/ai"
    print(f"Парсинг URL: {test_url}")
    
    try:
        data = parser.parse_program_info(test_url)
        print(f"✅ Успешно получены данные:")
        print(f"   - Название: {data.get('title', 'Не найдено')}")
        print(f"   - Дисциплины: {len(data.get('subjects', []))}")
        print(f"   - Выборные: {len(data.get('elective_subjects', []))}")
        print(f"   - Требования: {len(data.get('requirements', []))}")
    except Exception as e:
        print(f"❌ Ошибка при парсинге: {e}")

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
    
    parser = ProgramParser()
    assistant = AIAssistant()
    
    # Загружаем или парсим данные
    programs_data = parser.load_programs_data()
    if not programs_data:
        print("Данные не найдены, запускаем парсинг...")
        programs_data = parser.parse_all_programs()
        parser.save_programs_data(programs_data)
    
    print(f"✅ Загружено {len(programs_data)} программ")
    
    # Тестируем полный анализ
    analysis = assistant.analyze_programs(programs_data)
    print(f"📊 Анализ программ: {len(analysis)} символов")

if __name__ == "__main__":
    print("🚀 Запуск тестов чат-бота ИТМО\n")
    
    try:
        test_parser()
        test_ai_assistant()
        test_full_workflow()
        print("\n✅ Все тесты завершены успешно!")
    except Exception as e:
        print(f"\n❌ Ошибка в тестах: {e}")
