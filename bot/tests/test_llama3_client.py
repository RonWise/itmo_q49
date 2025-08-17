#!/usr/bin/env python3
"""
Тест для клиента Llama3
"""

import sys
import os

# Добавляем путь к src в sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from llama3_client import Llama3ClientSync
import time

def test_llama3_client():
    """Тестирование клиента Llama3"""
    print("🧪 Тестирование клиента Llama3...")
    
    client = Llama3ClientSync()
    
    try:
        # Проверка здоровья сервиса
        print("🏥 Проверка здоровья сервиса...")
        health = client.health_check()
        print(f"Статус: {health}")
        
        if health.get("status") == "healthy":
            print("✅ Llama3 сервис доступен")
            
            # Получение списка моделей
            print("📚 Получение списка моделей...")
            models = client.get_available_models()
            print(f"Доступные модели: {models}")
            
            # Тест генерации текста
            print("🤖 Тест генерации текста...")
            prompt = "Расскажи кратко о магистерских программах ИТМО"
            response = client.generate_text(prompt, max_tokens=200)
            
            if response:
                print(f"✅ Ответ получен: {response[:100]}...")
            else:
                print("❌ Не удалось получить ответ")
            
            # Тест анализа программ
            print("📊 Тест анализа программ...")
            analysis_prompt = "Сравни программы ИИ и AI Product"
            analysis = client.analyze_programs(analysis_prompt)
            
            if analysis:
                print(f"✅ Анализ получен: {analysis[:100]}...")
            else:
                print("❌ Не удалось получить анализ")
                
        else:
            print("❌ Llama3 сервис недоступен")
            print("💡 Убедитесь, что сервис запущен: docker-compose up llama3_service")
            
    except Exception as e:
        print(f"❌ Ошибка при тестировании: {e}")
    
    finally:
        client.close()

if __name__ == "__main__":
    test_llama3_client()
