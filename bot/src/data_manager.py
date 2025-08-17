"""
Модуль для работы с данными о магистерских программах
Загружает данные из локального файла в папке data
"""

import json
import os
import logging
from typing import Dict, List, Optional, Any
from datetime import datetime

logger = logging.getLogger(__name__)

class DataManager:
    """Менеджер для работы с данными о программах"""
    
    def __init__(self, data_file: str = None):
        """
        Инициализация менеджера данных
        
        Args:
            data_file: Путь к файлу с данными программ (если None, используется автоматический поиск)
        """
        if data_file is None:
            # Автоматический поиск файла данных
            possible_paths = [
                'data/programs_data.json',  # Из корня проекта
                '../../data/programs_data.json',  # Из bot/src
                '../data/programs_data.json',  # Из bot
            ]
            
            for path in possible_paths:
                if os.path.exists(path):
                    data_file = path
                    break
            else:
                # Если файл не найден, используем путь по умолчанию
                data_file = 'data/programs_data.json'
        
        self.data_file = data_file
        """
        Инициализация менеджера данных
        
        Args:
            data_file: Путь к файлу с данными программ
        """
        self.data_file = data_file
        self._data = None
        self._last_loaded = None
    
    def load_data(self) -> bool:
        """
        Загрузка данных из файла
        
        Returns:
            bool: True если данные успешно загружены
        """
        try:
            if not os.path.exists(self.data_file):
                logger.error(f"Файл данных не найден: {self.data_file}")
                return False
            
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self._data = json.load(f)
            
            self._last_loaded = datetime.now()
            logger.info(f"Данные успешно загружены из {self.data_file}")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при загрузке данных: {e}")
            return False
    
    def get_data(self) -> Optional[Dict[str, Any]]:
        """
        Получение всех данных
        
        Returns:
            Dict с данными программ или None
        """
        if self._data is None:
            if not self.load_data():
                return None
        return self._data
    
    def get_program(self, program_key: str) -> Optional[Dict[str, Any]]:
        """
        Получение данных конкретной программы
        
        Args:
            program_key: Ключ программы ('ai' или 'ai_product')
            
        Returns:
            Dict с данными программы или None
        """
        data = self.get_data()
        if data is None:
            return None
        
        return data.get(program_key)
    
    def get_all_programs(self) -> Dict[str, Dict[str, Any]]:
        """
        Получение всех программ (исключая метаданные)
        
        Returns:
            Dict с программами
        """
        data = self.get_data()
        if data is None:
            return {}
        
        # Исключаем метаданные
        programs = {k: v for k, v in data.items() if k != 'metadata'}
        return programs
    
    def get_program_titles(self) -> Dict[str, str]:
        """
        Получение названий всех программ
        
        Returns:
            Dict с ключами программ и их названиями
        """
        programs = self.get_all_programs()
        return {key: prog.get('title', 'Неизвестно') for key, prog in programs.items()}
    
    def get_program_subjects(self, program_key: str) -> List[str]:
        """
        Получение дисциплин программы
        
        Args:
            program_key: Ключ программы
            
        Returns:
            List дисциплин
        """
        program = self.get_program(program_key)
        if program is None:
            return []
        
        return program.get('subjects', [])
    
    def get_program_career(self, program_key: str) -> List[str]:
        """
        Получение карьерных перспектив программы
        
        Args:
            program_key: Ключ программы
            
        Returns:
            List карьерных позиций
        """
        program = self.get_program(program_key)
        if program is None:
            return []
        
        return program.get('career_prospects', [])
    
    def get_program_requirements(self, program_key: str) -> List[str]:
        """
        Получение требований программы
        
        Args:
            program_key: Ключ программы
            
        Returns:
            List требований
        """
        program = self.get_program(program_key)
        if program is None:
            return []
        
        return program.get('requirements', [])
    
    def get_program_description(self, program_key: str) -> str:
        """
        Получение описания программы
        
        Args:
            program_key: Ключ программы
            
        Returns:
            Описание программы
        """
        program = self.get_program(program_key)
        if program is None:
            return "Описание недоступно"
        
        return program.get('description', 'Описание недоступно')
    
    def get_program_faq(self, program_key: str) -> List[tuple]:
        """
        Получение FAQ программы
        
        Args:
            program_key: Ключ программы
            
        Returns:
            List кортежей (вопрос, ответ)
        """
        program = self.get_program(program_key)
        if program is None:
            return []
        
        return program.get('faq', [])
    
    def get_program_team(self, program_key: str) -> List[str]:
        """
        Получение команды программы
        
        Args:
            program_key: Ключ программы
            
        Returns:
            List участников команды
        """
        program = self.get_program(program_key)
        if program is None:
            return []
        
        return program.get('team', [])
    
    def search_programs(self, query: str) -> List[str]:
        """
        Поиск программ по запросу
        
        Args:
            query: Поисковый запрос
            
        Returns:
            List ключей подходящих программ
        """
        query_lower = query.lower()
        programs = self.get_all_programs()
        matching_programs = []
        
        for key, program in programs.items():
            # Поиск по названию
            title = program.get('title', '').lower()
            if query_lower in title:
                matching_programs.append(key)
                continue
            
            # Поиск по описанию
            description = program.get('description', '').lower()
            if query_lower in description:
                matching_programs.append(key)
                continue
            
            # Поиск по дисциплинам
            subjects = [s.lower() for s in program.get('subjects', [])]
            if any(query_lower in subject for subject in subjects):
                matching_programs.append(key)
                continue
        
        return list(set(matching_programs))  # Убираем дубликаты
    
    def get_metadata(self) -> Optional[Dict[str, Any]]:
        """
        Получение метаданных о данных
        
        Returns:
            Dict с метаданными или None
        """
        data = self.get_data()
        if data is None:
            return None
        
        return data.get('metadata')
    
    def is_data_fresh(self, max_age_hours: int = 24) -> bool:
        """
        Проверка актуальности данных
        
        Args:
            max_age_hours: Максимальный возраст данных в часах
            
        Returns:
            bool: True если данные актуальны
        """
        metadata = self.get_metadata()
        if metadata is None:
            return False
        
        parsed_at_str = metadata.get('parsed_at')
        if not parsed_at_str:
            return False
        
        try:
            parsed_at = datetime.fromisoformat(parsed_at_str)
            age = datetime.now() - parsed_at
            return age.total_seconds() < max_age_hours * 3600
        except Exception as e:
            logger.error(f"Ошибка при проверке актуальности данных: {e}")
            return False
    
    def get_statistics(self) -> Dict[str, Any]:
        """
        Получение статистики по данным
        
        Returns:
            Dict со статистикой
        """
        programs = self.get_all_programs()
        if not programs:
            return {}
        
        stats = {
            'total_programs': len(programs),
            'total_subjects': 0,
            'total_careers': 0,
            'total_requirements': 0,
            'total_faq_items': 0,
            'total_team_members': 0
        }
        
        for program in programs.values():
            stats['total_subjects'] += len(program.get('subjects', []))
            stats['total_careers'] += len(program.get('career_prospects', []))
            stats['total_requirements'] += len(program.get('requirements', []))
            stats['total_faq_items'] += len(program.get('faq', []))
            stats['total_team_members'] += len(program.get('team', []))
        
        return stats

# Глобальный экземпляр менеджера данных
data_manager = DataManager()

def get_data_manager() -> DataManager:
    """
    Получение глобального экземпляра менеджера данных
    
    Returns:
        DataManager экземпляр
    """
    return data_manager
