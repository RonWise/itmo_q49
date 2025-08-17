"""
Конфигурация Llama3 Service
"""

import os
from typing import List, Dict, Any

# Настройки Ollama
OLLAMA_HOST = os.getenv("OLLAMA_HOST", "http://localhost:11434")
OLLAMA_TIMEOUT = int(os.getenv("OLLAMA_TIMEOUT", "120"))

# Настройки FastAPI
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", "8003"))

# Настройки логирования
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", "logs/llama3_service.log")

# Модели по умолчанию (настраиваются через переменные окружения)
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "llama3:8b-instruct-q4_0")

# Список моделей для автоматической загрузки
MODELS_TO_LOAD = [
    os.getenv("DEFAULT_MODEL", "llama3:8b-instruct-q4_0"),  # Основная модель (8B параметров, квантизированная)
    "llama3:instruct",      # Альтернативная модель
    "llama3:8b-instruct",   # Альтернативная 8B модель
    "llama3:70b-instruct",  # Большая модель (70B параметров)
]

# Параметры генерации по умолчанию
DEFAULT_GENERATION_PARAMS = {
    "max_tokens": int(os.getenv("MAX_TOKENS", "2048")),
    "temperature": float(os.getenv("TEMPERATURE", "0.7")),
    "top_p": float(os.getenv("TOP_P", "0.9")),
    "top_k": int(os.getenv("TOP_K", "40")),
    "repeat_penalty": float(os.getenv("REPEAT_PENALTY", "1.1")),
    "stop": ["</s>", "Human:", "Assistant:"]
}

# Специальные промпты для анализа программ
PROGRAM_ANALYSIS_PROMPT = """Ты - эксперт по магистерским программам ИТМО. 
Анализируй информацию о программах и давай рекомендации абитуриентам.

Контекст программ:
{context}

Вопрос пользователя: {question}

Бэкграунд пользователя: {background}

Дай подробный и полезный ответ на основе предоставленной информации."""

# Настройки GPU
GPU_ENABLED = os.getenv("GPU_ENABLED", "true").lower() == "true"
GPU_MEMORY_LIMIT = os.getenv("GPU_MEMORY_LIMIT", "8GB")

# Настройки мониторинга
HEALTH_CHECK_INTERVAL = int(os.getenv("HEALTH_CHECK_INTERVAL", "30"))
MODEL_CHECK_INTERVAL = int(os.getenv("MODEL_CHECK_INTERVAL", "60"))

# Настройки кэширования
CACHE_ENABLED = os.getenv("CACHE_ENABLED", "true").lower() == "true"
CACHE_TTL = int(os.getenv("CACHE_TTL", "3600"))  # 1 час

# Настройки безопасности
MAX_REQUEST_SIZE = int(os.getenv("MAX_REQUEST_SIZE", "10485760"))  # 10MB
RATE_LIMIT_REQUESTS = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
RATE_LIMIT_WINDOW = int(os.getenv("RATE_LIMIT_WINDOW", "3600"))  # 1 час

# Специальные модели для разных задач
TASK_MODELS = {
    "program_analysis": os.getenv("PROGRAM_ANALYSIS_MODEL", "llama3:8b-instruct-q4_0"),
    "general_chat": os.getenv("GENERAL_CHAT_MODEL", "llama3:8b-instruct-q4_0"),
    "detailed_analysis": os.getenv("DETAILED_ANALYSIS_MODEL", "llama3:70b-instruct")
}

# Параметры для разных типов задач
TASK_PARAMS = {
    "program_analysis": {
        "temperature": float(os.getenv("PROGRAM_ANALYSIS_TEMPERATURE", "0.3")),  # Более консервативные ответы
        "max_tokens": int(os.getenv("PROGRAM_ANALYSIS_MAX_TOKENS", "1024")),
        "top_p": float(os.getenv("PROGRAM_ANALYSIS_TOP_P", "0.8"))
    },
    "general_chat": {
        "temperature": float(os.getenv("GENERAL_CHAT_TEMPERATURE", "0.7")),  # Более креативные ответы
        "max_tokens": int(os.getenv("GENERAL_CHAT_MAX_TOKENS", "2048")),
        "top_p": float(os.getenv("GENERAL_CHAT_TOP_P", "0.9"))
    },
    "detailed_analysis": {
        "temperature": float(os.getenv("DETAILED_ANALYSIS_TEMPERATURE", "0.2")),  # Очень точные ответы
        "max_tokens": int(os.getenv("DETAILED_ANALYSIS_MAX_TOKENS", "4096")),
        "top_p": float(os.getenv("DETAILED_ANALYSIS_TOP_P", "0.7"))
    }
}

def get_model_config(model_name: str) -> Dict[str, Any]:
    """Получение конфигурации для конкретной модели"""
    base_config = DEFAULT_GENERATION_PARAMS.copy()
    
    # Специфичные настройки для разных моделей
    if "70b" in model_name:
        base_config.update({
            "max_tokens": int(os.getenv("70B_MAX_TOKENS", "4096")),
            "temperature": float(os.getenv("70B_TEMPERATURE", "0.2"))
        })
    elif "8b" in model_name and "q4" in model_name:
        # Квантизированная модель - более быстрая, но менее точная
        base_config.update({
            "max_tokens": int(os.getenv("8B_Q4_MAX_TOKENS", "1024")),
            "temperature": float(os.getenv("8B_Q4_TEMPERATURE", "0.7"))
        })
    elif "8b" in model_name:
        base_config.update({
            "max_tokens": int(os.getenv("8B_MAX_TOKENS", "1024")),
            "temperature": float(os.getenv("8B_TEMPERATURE", "0.7"))
        })
    
    return base_config

def get_task_config(task_type: str) -> Dict[str, Any]:
    """Получение конфигурации для конкретной задачи"""
    return TASK_PARAMS.get(task_type, DEFAULT_GENERATION_PARAMS.copy())

def validate_model_name(model_name: str) -> bool:
    """Проверка валидности имени модели"""
    return model_name in MODELS_TO_LOAD or any(
        model_name.startswith("llama3") for model_name in MODELS_TO_LOAD
    )
