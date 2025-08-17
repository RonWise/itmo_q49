#!/usr/bin/env python3
"""
Скрипт для инициализации моделей в Ollama
"""

import subprocess
import time
import requests
import json

def wait_for_ollama():
    """Ожидание запуска Ollama"""
    print("Ожидание запуска Ollama...")
    for i in range(30):
        try:
            response = requests.get("http://localhost:11434/api/tags", timeout=5)
            if response.status_code == 200:
                print("Ollama запущен успешно")
                return True
        except:
            pass
        time.sleep(2)
    
    print("Ollama не запустился в течение 60 секунд")
    return False

def get_available_models():
    """Получение списка доступных моделей"""
    try:
        response = requests.get("http://localhost:11434/api/tags", timeout=10)
        if response.status_code == 200:
            data = response.json()
            models = [model["name"] for model in data.get("models", [])]
            return models
    except Exception as e:
        print(f"Ошибка получения моделей: {e}")
    
    return []

def pull_model(model_name):
    """Загрузка модели"""
    print(f"Загрузка модели {model_name}...")
    
    try:
        process = subprocess.run(
            ["/bin/ollama", "pull", model_name],
            capture_output=True,
            text=True,
            timeout=1800  # 30 минут таймаут
        )
        
        if process.returncode == 0:
            print(f"Модель {model_name} успешно загружена")
            return True
        else:
            print(f"Ошибка загрузки модели {model_name}: {process.stderr}")
            return False
            
    except subprocess.TimeoutExpired:
        print(f"Таймаут загрузки модели {model_name}")
        return False
    except Exception as e:
        print(f"Ошибка загрузки модели {model_name}: {e}")
        return False

def main():
    """Основная функция"""
    print("Инициализация моделей Ollama...")
    
    # Ожидание запуска Ollama
    if not wait_for_ollama():
        return
    
    # Список моделей для загрузки
    models_to_load = [
        "llama3:instruct",
        "llama3:8b-instruct",
        "llama3:70b-instruct"
    ]
    
    # Получение уже загруженных моделей
    available_models = get_available_models()
    print(f"Доступные модели: {available_models}")
    
    # Загрузка недостающих моделей
    for model in models_to_load:
        if model not in available_models:
            print(f"Модель {model} не найдена, загружаем...")
            success = pull_model(model)
            if success:
                available_models.append(model)
        else:
            print(f"Модель {model} уже загружена")
    
    print("Инициализация завершена")
    print(f"Доступные модели: {get_available_models()}")

if __name__ == "__main__":
    main()
