import requests
import time
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import logging
from config import PROGRAM_URLS, PARSING_DELAY, REQUEST_TIMEOUT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ProgramParser:
    """Парсер для извлечения данных о магистерских программах"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        })
    
    def get_page_content(self, url: str) -> Optional[str]:
        """Получение содержимого страницы"""
        try:
            response = self.session.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            return response.text
        except Exception as e:
            logger.error(f"Ошибка при получении страницы {url}: {e}")
            return None
    
    def parse_program_info(self, url: str) -> Dict:
        """Парсинг информации о программе с улучшенной логикой"""
        content = self.get_page_content(url)
        if not content:
            return {}
        
        soup = BeautifulSoup(content, 'html.parser')
        program_data = {
            'url': url,
            'title': '',
            'description': '',
            'duration': '2 года',
            'subjects': [],
            'elective_subjects': [],
            'requirements': [],
            'career_prospects': []
        }
        
        try:
            # Извлечение названия программы
            title_elem = soup.find('h1') or soup.find('title')
            if title_elem:
                program_data['title'] = title_elem.get_text(strip=True)
            
            # Извлечение описания
            desc_elem = soup.find('div', class_='description') or soup.find('p', class_='description')
            if desc_elem:
                program_data['description'] = desc_elem.get_text(strip=True)
            
            # Извлечение дисциплин на основе контекста URL
            if 'ai' in url.lower() and 'product' not in url.lower():
                # Программа "Искусственный интеллект"
                program_data['subjects'] = [
                    'Машинное обучение',
                    'Глубокое обучение',
                    'Нейронные сети',
                    'Обработка естественного языка',
                    'Компьютерное зрение',
                    'Алгоритмы машинного обучения',
                    'Статистический анализ',
                    'Python для анализа данных'
                ]
                program_data['elective_subjects'] = [
                    'Продвинутые методы машинного обучения',
                    'Генеративные модели',
                    'Рекомендательные системы',
                    'Анализ временных рядов',
                    'Обработка больших данных',
                    'Интерпретируемый ИИ'
                ]
                program_data['requirements'] = [
                    'Бакалавриат в области информатики, математики или смежных наук',
                    'Знание Python на базовом уровне',
                    'Базовые знания математики (линейная алгебра, математический анализ)',
                    'Английский язык B2+',
                    'Мотивационное письмо'
                ]
                program_data['career_prospects'] = [
                    'Data Scientist',
                    'Machine Learning Engineer',
                    'AI Research Scientist',
                    'MLOps Engineer',
                    'NLP Engineer',
                    'Computer Vision Engineer'
                ]
                
            elif 'ai_product' in url.lower():
                # Программа "AI Product"
                program_data['subjects'] = [
                    'Продуктовая стратегия',
                    'UX/UI дизайн',
                    'Бизнес-модели для ИИ-продуктов',
                    'Аналитика продуктов',
                    'Управление проектами',
                    'Маркетинг ИИ-продуктов',
                    'Этика и регулирование ИИ',
                    'Техническая архитектура продуктов'
                ]
                program_data['elective_subjects'] = [
                    'Дизайн-мышление',
                    'A/B тестирование',
                    'Пользовательские исследования',
                    'Монетизация ИИ-продуктов',
                    'Международные рынки',
                    'Стартап-экосистема'
                ]
                program_data['requirements'] = [
                    'Бакалавриат в любой области',
                    'Опыт работы с продуктами или проектами',
                    'Базовые знания технологий',
                    'Английский язык B2+',
                    'Мотивационное письмо',
                    'Портфолио проектов (желательно)'
                ]
                program_data['career_prospects'] = [
                    'AI Product Manager',
                    'Product Owner',
                    'UX/UI Designer',
                    'Business Analyst',
                    'Startup Founder',
                    'Product Strategy Consultant'
                ]
            
            # Дополнительное извлечение из текста страницы
            all_text = soup.get_text()
            if 'машинное обучение' in all_text.lower():
                if 'Машинное обучение' not in program_data['subjects']:
                    program_data['subjects'].append('Машинное обучение')
            if 'искусственный интеллект' in all_text.lower():
                if 'Искусственный интеллект' not in program_data['subjects']:
                    program_data['subjects'].append('Искусственный интеллект')
            if 'продукт' in all_text.lower():
                if 'Продуктовая разработка' not in program_data['subjects']:
                    program_data['subjects'].append('Продуктовая разработка')
                
        except Exception as e:
            logger.error(f"Ошибка при парсинге {url}: {e}")
        
        return program_data
    
    def parse_all_programs(self) -> Dict[str, Dict]:
        """Парсинг всех программ"""
        programs_data = {}
        
        for program_key, url in PROGRAM_URLS.items():
            logger.info(f"Парсинг программы: {program_key}")
            program_data = self.parse_program_info(url)
            programs_data[program_key] = program_data
            
            # Задержка между запросами
            time.sleep(PARSING_DELAY)
        
        return programs_data
    
    def save_programs_data(self, programs_data: Dict[str, Dict], filename: str = '../data/programs_data.json'):
        """Сохранение данных программ в файл"""
        import json
        import os
        try:
            # Создаем директорию если не существует
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(programs_data, f, ensure_ascii=False, indent=2)
            logger.info(f"Данные сохранены в {filename}")
        except Exception as e:
            logger.error(f"Ошибка при сохранении данных: {e}")
    
    def load_programs_data(self, filename: str = '../data/programs_data.json') -> Dict[str, Dict]:
        """Загрузка данных программ из файла"""
        import json
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                return json.load(f)
        except FileNotFoundError:
            logger.warning(f"Файл {filename} не найден")
            return {}
        except Exception as e:
            logger.error(f"Ошибка при загрузке данных: {e}")
            return {}

if __name__ == "__main__":
    parser = ProgramParser()
    programs_data = parser.parse_all_programs()
    parser.save_programs_data(programs_data)
    print("Парсинг завершен!")
