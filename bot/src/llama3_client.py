#!/usr/bin/env python3
"""
Клиент для подключения к сервису Llama3
"""

import httpx
import asyncio
from typing import Dict, Any, Optional, List
from loguru import logger

class Llama3Client:
    """Клиент для работы с сервисом Llama3"""
    
    def __init__(self, base_url: str = "http://localhost:8003"):
        self.base_url = base_url
        self.client = httpx.AsyncClient(timeout=120.0)
    
    async def health_check(self) -> Dict[str, Any]:
        """Проверка здоровья сервиса"""
        try:
            response = await self.client.get(f"{self.base_url}/health")
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Ошибка health check: {response.status_code}")
                return {"status": "error", "message": f"HTTP {response.status_code}"}
        except Exception as e:
            logger.error(f"Ошибка подключения к Llama3 сервису: {e}")
            return {"status": "error", "message": str(e)}
    
    async def generate_text(self, 
                          prompt: str, 
                          model: str = "llama3:instruct",
                          max_tokens: int = 2048,
                          temperature: float = 0.7,
                          context: Optional[str] = None) -> Optional[str]:
        """Генерация текста"""
        try:
            payload = {
                "prompt": prompt,
                "model": model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "context": context
            }
            
            response = await self.client.post(f"{self.base_url}/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("text", "")
            else:
                logger.error(f"Ошибка генерации текста: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Ошибка генерации текста: {e}")
            return None
    
    async def analyze_programs(self, 
                             prompt: str, 
                             model: str = "llama3:instruct",
                             user_background: str = "") -> Optional[str]:
        """Анализ программ магистратуры"""
        try:
            payload = {
                "prompt": prompt,
                "model": model,
                "user_background": user_background
            }
            
            response = await self.client.post(f"{self.base_url}/analyze_programs", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("text", "")
            else:
                logger.error(f"Ошибка анализа программ: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Ошибка анализа программ: {e}")
            return None
    
    async def get_available_models(self) -> List[str]:
        """Получение списка доступных моделей"""
        try:
            response = await self.client.get(f"{self.base_url}/models")
            if response.status_code == 200:
                data = response.json()
                return data.get("models", [])
            else:
                logger.error(f"Ошибка получения моделей: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Ошибка получения моделей: {e}")
            return []
    
    async def pull_model(self, model_name: str) -> bool:
        """Загрузка модели"""
        try:
            response = await self.client.post(f"{self.base_url}/models/{model_name}/pull")
            if response.status_code == 200:
                logger.info(f"Модель {model_name} успешно загружена")
                return True
            else:
                logger.error(f"Ошибка загрузки модели {model_name}: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Ошибка загрузки модели {model_name}: {e}")
            return False
    
    async def close(self):
        """Закрытие клиента"""
        await self.client.aclose()

# Синхронная обертка для совместимости
class Llama3ClientSync:
    """Синхронная обертка для Llama3Client"""
    
    def __init__(self, base_url: str = "http://localhost:8003"):
        self.base_url = base_url
        self.client = httpx.Client(timeout=120.0)
    
    def health_check(self) -> Dict[str, Any]:
        """Проверка здоровья сервиса"""
        try:
            response = self.client.get(f"{self.base_url}/health")
            if response.status_code == 200:
                return response.json()
            else:
                logger.error(f"Ошибка health check: {response.status_code}")
                return {"status": "error", "message": f"HTTP {response.status_code}"}
        except Exception as e:
            logger.error(f"Ошибка подключения к Llama3 сервису: {e}")
            return {"status": "error", "message": str(e)}
    
    def generate_text(self, 
                     prompt: str, 
                     model: str = "llama3:8b-instruct-q4_0",
                     max_tokens: int = 2048,
                     temperature: float = 0.7,
                     context: Optional[str] = None) -> Optional[str]:
        """Генерация текста"""
        try:
            payload = {
                "prompt": prompt,
                "model": model,
                "max_tokens": max_tokens,
                "temperature": temperature,
                "context": context
            }
            
            response = self.client.post(f"{self.base_url}/generate", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("text", "")
            else:
                logger.error(f"Ошибка генерации текста: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Ошибка генерации текста: {e}")
            return None
    
    def analyze_programs(self, 
                        prompt: str, 
                        model: str = "llama3:8b-instruct-q4_0",
                        user_background: str = "",
                        conversation_history: Optional[List[Dict[str, str]]] = None) -> Optional[str]:
        """Анализ программ магистратуры"""
        try:
            payload = {
                "prompt": prompt,
                "model": model,
                "user_background": user_background,
                "conversation_history": conversation_history or []
            }
            
            response = self.client.post(f"{self.base_url}/analyze_programs", json=payload)
            
            if response.status_code == 200:
                data = response.json()
                return data.get("text", "")
            else:
                logger.error(f"Ошибка анализа программ: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"Ошибка анализа программ: {e}")
            return None
    
    def get_available_models(self) -> List[str]:
        """Получение списка доступных моделей"""
        try:
            response = self.client.get(f"{self.base_url}/models")
            if response.status_code == 200:
                data = response.json()
                return data.get("models", [])
            else:
                logger.error(f"Ошибка получения моделей: {response.status_code}")
                return []
        except Exception as e:
            logger.error(f"Ошибка получения моделей: {e}")
            return []
    
    def pull_model(self, model_name: str) -> bool:
        """Загрузка модели"""
        try:
            response = self.client.post(f"{self.base_url}/models/{model_name}/pull")
            if response.status_code == 200:
                logger.info(f"Модель {model_name} успешно загружена")
                return True
            else:
                logger.error(f"Ошибка загрузки модели {model_name}: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"Ошибка загрузки модели {model_name}: {e}")
            return False
    
    def close(self):
        """Закрытие клиента"""
        self.client.close()
