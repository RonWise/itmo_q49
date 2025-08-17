#!/usr/bin/env python3
"""
Llama3 Service

Упрощенный сервис для работы с Llama3 через Ollama API.
Предоставляет REST API для генерации текста и анализа программ.
"""

import os
import asyncio
import time
import json
from datetime import datetime
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from loguru import logger
import httpx

# Настройка логирования
try:
    logger.add("logs/llama3_service.log", rotation="10 MB", level="INFO")
except PermissionError:
    logger.warning("Не удалось создать файл логов, используем только консоль")

# Модели запросов
class GenerateRequest(BaseModel):
    prompt: str
    model: str = "llama3:8b-instruct-q4_0"
    max_tokens: int = 2048
    temperature: float = 0.7
    top_p: float = 0.9

class AnalyzeProgramsRequest(BaseModel):
    prompt: str
    model: str = "llama3:8b-instruct-q4_0"
    user_background: Optional[str] = ""
    conversation_history: Optional[List[Dict[str, str]]] = []

class GenerateResponse(BaseModel):
    text: str
    model: str
    tokens_used: int
    generation_time: float
    timestamp: str

class HealthResponse(BaseModel):
    status: str
    ollama_status: str
    models_available: List[str]

# Создание FastAPI приложения
app = FastAPI(
    title="Llama3 Service",
    description="Упрощенный сервис для работы с Llama3 через Ollama API",
    version="1.0.0"
)

# Конфигурация
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://ollama:11434")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3:8b-instruct-q4_0")
PROGRAMS_DATA_PATH = "/app/data/programs_data.json"

def load_programs_data() -> Dict[str, Dict]:
    """Загрузка данных о программах"""
    try:
        with open(PROGRAMS_DATA_PATH, 'r', encoding='utf-8') as f:
            return json.load(f)
    except FileNotFoundError:
        logger.warning(f"Файл {PROGRAMS_DATA_PATH} не найден")
        return {}
    except Exception as e:
        logger.error(f"Ошибка при загрузке данных программ: {e}")
        return {}

def format_programs_context(programs_data: Dict[str, Dict], user_background: str = "") -> str:
    """Форматирование контекста с данными программ"""
    context = "ПРОГРАММЫ МАГИСТРАТУРЫ ИТМО:\n\n"
    
    # Список служебных полей, которые не являются программами
    service_fields = {'metadata'}
    
    for program_key, program_data in programs_data.items():
        # Пропускаем служебные поля
        if program_key in service_fields:
            continue
        
        # Основная информация
        context += f"ПРОГРАММА: {program_data.get('title', program_key.upper())}\n"
        context += f"Описание: {program_data.get('description', 'Описание не предоставлено')}\n"
        context += f"Длительность: {program_data.get('duration', 'Не указана')}\n"
        context += f"Язык: {program_data.get('language', 'Не указан')}\n"
        context += f"Направление: {program_data.get('direction', 'Не указано')}\n"
        
        # Дисциплины
        subjects = program_data.get('subjects', [])
        if subjects:
            context += f"Дисциплины ({len(subjects)} предметов):\n"
            for subject in subjects[:15]:  # Показываем первые 15
                context += f"- {subject}\n"
            if len(subjects) > 15:
                context += f"- ... и еще {len(subjects) - 15} дисциплин\n"
            context += "\n"
        
        # Выборные дисциплины
        elective_subjects = program_data.get('elective_subjects', [])
        if elective_subjects:
            context += f"Выборные дисциплины ({len(elective_subjects)} предметов):\n"
            for subject in elective_subjects[:10]:
                context += f"- {subject}\n"
            if len(elective_subjects) > 10:
                context += f"- ... и еще {len(elective_subjects) - 10} дисциплин\n"
            context += "\n"
        
        # Требования
        requirements = program_data.get('requirements', [])
        if requirements:
            context += f"Требования для поступления:\n"
            for req in requirements:
                context += f"- {req}\n"
            context += "\n"
        
        # Стоимость обучения
        education_cost = program_data.get('education_cost', {})
        if education_cost:
            rubles = education_cost.get('russian_rubles')
            if rubles:
                context += f"Стоимость обучения: {rubles:,} рублей в год\n\n"
        
        # Места для поступления
        admission_places = program_data.get('admission_places', {})
        if admission_places:
            context += f"Места для поступления: бюджетные - {admission_places.get('budget', 0)}, контрактные - {admission_places.get('contract', 0)}\n\n"
        
        context += "---\n\n"
    
    if user_background:
        context += f"Бэкграунд пользователя: {user_background}\n\n"
    
    return context

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка здоровья сервиса"""
    try:
        # Проверка Ollama
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_HOST}/api/tags", timeout=5)
            ollama_status = "healthy" if response.status_code == 200 else "unhealthy"
            
            # Получение списка моделей
            models = []
            if response.status_code == 200:
                data = response.json()
                models = [model["name"] for model in data.get("models", [])]
    except Exception as e:
        logger.error(f"Ошибка при проверке Ollama: {e}")
        ollama_status = "unhealthy"
        models = []
    
    return HealthResponse(
        status="healthy",
        ollama_status=ollama_status,
        models_available=models
    )

@app.post("/generate", response_model=GenerateResponse)
async def generate_text(request: GenerateRequest):
    """Генерация текста с помощью Llama3"""
    start_time = time.time()
    
    try:
        # Добавляем требование русского языка к промпту
        russian_prompt = f"{request.prompt}\n\nВАЖНО: Отвечай ТОЛЬКО на русском языке!"
        
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{OLLAMA_HOST}/api/generate",
                json={
                    "model": request.model,
                    "prompt": russian_prompt,
                    "stream": False,
                    "options": {
                        "num_predict": request.max_tokens,
                        "temperature": request.temperature,
                        "top_p": request.top_p
                    }
                },
                timeout=120
            )
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail="Ошибка Ollama API")
            
            data = response.json()
            generated_text = data.get("response", "")
            tokens_used = data.get("eval_count", 0)
            
            generation_time = time.time() - start_time
            
            return GenerateResponse(
                text=generated_text,
                model=request.model,
                tokens_used=tokens_used,
                generation_time=generation_time,
                timestamp=datetime.now().isoformat()
            )
            
    except Exception as e:
        logger.error(f"Ошибка при генерации текста: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка генерации: {str(e)}")

@app.post("/analyze_programs")
async def analyze_programs(request: AnalyzeProgramsRequest):
    """Анализ программ магистратуры"""
    # Загружаем данные программ
    programs_data = load_programs_data()
    
    if not programs_data:
        raise HTTPException(status_code=500, detail="Данные о программах не найдены")
    
    # Формируем контекст с данными программ
    context = format_programs_context(programs_data, request.user_background)
    
    # Формируем историю диалога (только вопросы пользователя)
    conversation_context = ""
    if request.conversation_history:
        recent_questions = []
        for message in request.conversation_history[-3:]:  # Последние 3 вопроса
            question = message.get('question', '')
            if question:
                recent_questions.append(question)
        
        if recent_questions:
            conversation_context = "\n\nПредыдущие вопросы пользователя:\n"
            for i, question in enumerate(recent_questions, 1):
                conversation_context += f"{i}. {question}\n"
    
    # Формируем полный промпт
    analysis_prompt = f"""
Ты - помощник для абитуриентов магистратуры ИТМО. Отвечай на вопросы пользователя на основе предоставленной информации о программах.

ИНФОРМАЦИЯ О ПРОГРАММАХ:
{context}

{conversation_context}

ТЕКУЩИЙ ВОПРОС: {request.prompt}

ИНСТРУКЦИИ:
- Отвечай ТОЛЬКО на русском языке
- Отвечай ТОЛЬКО на текущий вопрос пользователя
- НЕ повторяй информацию из предыдущих ответов
- Если вопрос связан с предыдущими, используй контекст, но давай новый ответ
- Будь кратким и конкретным
- Если нужно, используй информацию о программах из контекста выше

ОТВЕТ:
"""
    
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{OLLAMA_HOST}/api/generate",
                json={
                    "model": request.model,
                    "prompt": analysis_prompt,
                    "stream": False,
                    "options": {
                        "num_predict": 1024,
                        "temperature": 0.3,
                        "top_p": 0.8
                    }
                },
                timeout=120
            )
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail="Ошибка Ollama API")
            
            data = response.json()
            return {
                "text": data.get("response", ""),
                "model": request.model,
                "timestamp": datetime.now().isoformat()
            }
            
    except Exception as e:
        logger.error(f"Ошибка при анализе программ: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка анализа: {str(e)}")

@app.get("/models")
async def get_models():
    """Получение списка доступных моделей"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(f"{OLLAMA_HOST}/api/tags", timeout=10)
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail="Ошибка Ollama API")
            
            data = response.json()
            return {
                "models": data.get("models", []),
                "timestamp": datetime.now().isoformat()
            }
            
    except Exception as e:
        logger.error(f"Ошибка при получении моделей: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка получения моделей: {str(e)}")

@app.post("/models/{model}/pull")
async def pull_model(model: str):
    """Загрузка модели"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                f"{OLLAMA_HOST}/api/pull",
                json={"name": model},
                timeout=300
            )
            
            if response.status_code != 200:
                raise HTTPException(status_code=response.status_code, detail="Ошибка загрузки модели")
            
            return {
                "message": f"Модель {model} загружена успешно",
                "timestamp": datetime.now().isoformat()
            }
            
    except Exception as e:
        logger.error(f"Ошибка при загрузке модели {model}: {e}")
        raise HTTPException(status_code=500, detail=f"Ошибка загрузки модели: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    
    # Создание директории для логов
    os.makedirs("logs", exist_ok=True)
    
    logger.info("Запуск Llama3 Service...")
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8003,
        reload=True,
        log_level="info"
    )
