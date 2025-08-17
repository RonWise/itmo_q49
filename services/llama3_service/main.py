#!/usr/bin/env python3
"""
Llama3 Service

Сервис для работы с Llama3 через Ollama API.
Предоставляет REST API для генерации текста и анализа программ.
"""

import os
import asyncio
import time
import subprocess
import json
from datetime import datetime
from typing import Dict, Any, Optional, List
from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel
from loguru import logger
import httpx
from contextlib import asynccontextmanager
import gc

# Настройка логирования
logger.add("logs/llama3_service.log", rotation="10 MB", level="INFO")

# Модели запросов
class GenerateRequest(BaseModel):
    prompt: str
    model: str = "llama3:instruct"
    max_tokens: int = 2048
    temperature: float = 0.7
    top_p: float = 0.9
    context: Optional[str] = None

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
    gpu_info: Optional[Dict[str, Any]]

# Глобальные переменные
llm_service: Optional[Any] = None
available_models: List[str] = []

@asynccontextmanager
async def lifespan(app: FastAPI):
    """Управление жизненным циклом приложения"""
    global llm_service, available_models
    
    logger.info("Запуск Llama3 Service...")
    
    # Инициализация Ollama
    await initialize_ollama()
    
    # Загрузка доступных моделей
    available_models = await get_available_models()
    
    logger.info(f"Llama3 Service запущен. Доступные модели: {available_models}")
    
    yield
    
    logger.info("Остановка Llama3 Service...")

# Создание FastAPI приложения
app = FastAPI(
    title="Llama3 Service",
    description="Сервис для работы с Llama3 через Ollama API",
    version="1.0.0",
    lifespan=lifespan
)

async def initialize_ollama():
    """Инициализация Ollama"""
    try:
        # Запуск Ollama в фоновом режиме
        subprocess.Popen(["/bin/ollama", "serve"], 
                        stdout=subprocess.DEVNULL, 
                        stderr=subprocess.DEVNULL)
        
        # Ожидание запуска Ollama
        for i in range(30):
            try:
                async with httpx.AsyncClient() as client:
                    response = await client.get("http://localhost:11434/api/tags", timeout=5)
                    if response.status_code == 200:
                        logger.info("Ollama успешно запущен")
                        return
            except:
                pass
            await asyncio.sleep(2)
        
        logger.warning("Ollama не удалось запустить в течение 60 секунд")
        
    except Exception as e:
        logger.error(f"Ошибка инициализации Ollama: {e}")

async def get_available_models() -> List[str]:
    """Получение списка доступных моделей"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:11434/api/tags", timeout=10)
            if response.status_code == 200:
                data = response.json()
                models = [model["name"] for model in data.get("models", [])]
                logger.info(f"Доступные модели: {models}")
                return models
    except Exception as e:
        logger.error(f"Ошибка получения моделей: {e}")
    
    return []

async def pull_model(model_name: str):
    """Загрузка модели"""
    try:
        logger.info(f"Загрузка модели {model_name}...")
        
        # Запуск команды pull
        process = subprocess.Popen(
            ["/bin/ollama", "pull", model_name],
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True
        )
        
        # Ожидание завершения
        stdout, stderr = process.communicate()
        
        if process.returncode == 0:
            logger.info(f"Модель {model_name} успешно загружена")
            return True
        else:
            logger.error(f"Ошибка загрузки модели {model_name}: {stderr}")
            return False
            
    except Exception as e:
        logger.error(f"Ошибка загрузки модели {model_name}: {e}")
        return False

async def generate_text(request: GenerateRequest) -> GenerateResponse:
    """Генерация текста с помощью Llama3"""
    start_time = time.time()
    
    try:
        # Проверка доступности модели
        if request.model not in available_models:
            logger.info(f"Модель {request.model} не найдена, загружаем...")
            success = await pull_model(request.model)
            if success:
                available_models.append(request.model)
            else:
                raise HTTPException(status_code=400, detail=f"Не удалось загрузить модель {request.model}")
        
        # Формирование промпта
        prompt = request.prompt
        if request.context:
            prompt = f"Context: {request.context}\n\nQuestion: {request.prompt}\n\nAnswer:"
        
        # Параметры генерации
        generation_params = {
            "model": request.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "num_predict": request.max_tokens,
                "temperature": request.temperature,
                "top_p": request.top_p,
                "top_k": 40,
                "repeat_penalty": 1.1
            }
        }
        
        # Отправка запроса к Ollama
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "http://localhost:11434/api/generate",
                json=generation_params,
                timeout=120
            )
            
            if response.status_code != 200:
                raise HTTPException(status_code=500, detail="Ошибка генерации текста")
            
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
        logger.error(f"Ошибка генерации текста: {e}")
        raise HTTPException(status_code=500, detail=str(e))

def get_gpu_info() -> Optional[Dict[str, Any]]:
    """Получение информации о GPU"""
    try:
        import torch
        if not torch.cuda.is_available():
            return None
        
        gpu_info = {}
        for i in range(torch.cuda.device_count()):
            gpu_info[f"gpu_{i}"] = {
                "name": torch.cuda.get_device_name(i),
                "total_memory": torch.cuda.get_device_properties(i).total_memory / 1024**3,
                "allocated_memory": torch.cuda.memory_allocated(i) / 1024**3,
                "free_memory": (torch.cuda.get_device_properties(i).total_memory - torch.cuda.memory_allocated(i)) / 1024**3
            }
        return gpu_info
    except ImportError:
        return None
    except Exception as e:
        logger.error(f"Ошибка получения информации о GPU: {e}")
        return None

@app.get("/health", response_model=HealthResponse)
async def health_check():
    """Проверка здоровья сервиса"""
    try:
        # Проверка Ollama
        async with httpx.AsyncClient() as client:
            response = await client.get("http://localhost:11434/api/tags", timeout=5)
            ollama_status = "healthy" if response.status_code == 200 else "unhealthy"
    except:
        ollama_status = "unhealthy"
    
    return HealthResponse(
        status="healthy",
        ollama_status=ollama_status,
        models_available=available_models,
        gpu_info=get_gpu_info()
    )

@app.post("/generate", response_model=GenerateResponse)
async def generate(request: GenerateRequest):
    """Генерация текста"""
    return await generate_text(request)

@app.post("/analyze_programs")
async def analyze_programs(request: GenerateRequest):
    """Анализ программ магистратуры"""
    # Специальный промпт для анализа программ
    analysis_prompt = f"""
Ты - эксперт по магистерским программам ИТМО. Проанализируй следующую информацию и дай рекомендации:

{request.prompt}

Дай структурированный ответ с рекомендациями по выбору программы, дисциплинам и карьерным перспективам.
"""
    
    request.prompt = analysis_prompt
    return await generate_text(request)

@app.get("/models")
async def list_models():
    """Список доступных моделей"""
    return {"models": available_models}

@app.post("/models/{model_name}/pull")
async def pull_model_endpoint(model_name: str):
    """Загрузка модели"""
    success = await pull_model(model_name)
    if success:
        available_models.append(model_name)
        return {"status": "success", "message": f"Модель {model_name} загружена"}
    else:
        raise HTTPException(status_code=400, detail=f"Не удалось загрузить модель {model_name}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8003)
