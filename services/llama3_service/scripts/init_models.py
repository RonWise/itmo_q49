#!/usr/bin/env python3
"""
Скрипт для инициализации моделей Ollama
"""

import os
import asyncio
import httpx
from loguru import logger

# Конфигурация
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://ollama:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3:8b-instruct-q4_0")

async def check_model_exists(model_name: str) -> bool:
    """Проверка существования модели"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_HOST}/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                models = [model["name"] for model in data.get("models", [])]
                return model_name in models
    except Exception as e:
        logger.error(f"Ошибка при проверке модели {model_name}: {e}")
    return False

async def pull_model(model_name: str) -> bool:
    """Загрузка модели"""
    try:
        logger.info(f"Загрузка модели {model_name}...")
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{OLLAMA_HOST}/api/pull",
                json={"name": model_name},
                timeout=300
            )
            
            if response.status_code == 200:
                logger.info(f"Модель {model_name} успешно загружена")
                return True
            else:
                logger.error(f"Ошибка загрузки модели {model_name}: {response.status_code}")
                return False
                
    except Exception as e:
        logger.error(f"Ошибка загрузки модели {model_name}: {e}")
        return False

async def init_models():
    """Инициализация моделей"""
    logger.info("Начало инициализации моделей...")
    
    # Список моделей для загрузки
    models_to_load = [
        DEFAULT_MODEL,
        "llama3:8b-instruct",  # Альтернативная версия
    ]
    
    for model in models_to_load:
        if not await check_model_exists(model):
            logger.info(f"Модель {model} не найдена, загружаем...")
            success = await pull_model(model)
            if success:
                logger.info(f"Модель {model} готова к использованию")
            else:
                logger.warning(f"Не удалось загрузить модель {model}")
        else:
            logger.info(f"Модель {model} уже загружена")
    
    logger.info("Инициализация моделей завершена")

if __name__ == "__main__":
    asyncio.run(init_models())
