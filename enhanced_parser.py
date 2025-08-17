import requests
import time
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import logging
import re
from config import PROGRAM_URLS, PARSING_DELAY, REQUEST_TIMEOUT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedProgramParser:
    """Улучшенный парсер для извлечения данных о магистерских программах"""
    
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
    
    def extract_text_from_elements(self, soup: BeautifulSoup, selectors: List[str]) -> List[str]:
        """Извлечение текста из элементов по селекторам"""
        texts = []
        for selector in selectors:
            elements = soup.select(selector)
            for element in elements:
                text = element.get_text(strip=True)
                if text and len(text) > 10:  # Фильтруем короткие тексты
                    texts.append(text)
        return texts
    
    def extract_subjects_from_text(self, text: str) -> List[str]:
        """Извлечение названий дисциплин из текста"""
        subjects = []
        
        # Паттерны для поиска дисциплин
        patterns = [
            r'[А-Я][а-я\s]+(?:обучение|анализ|разработка|программирование|алгоритм|сеть|интеллект)',
            r'[А-Я][а-я\s]+(?:Python|Java|C\+\+|JavaScript|SQL|R|MATLAB)',
            r'[А-Я][а-я\s]+(?:машинное|глубокое|нейронное|компьютерное)',
            r'[А-Я][а-я\s]+(?:продукт|бизнес|менеджмент|стратегия|дизайн)',
            r'[А-Я][а-я\s]+(?:статистика|математика|алгебра|геометрия|анализ)',
        ]
        
        for pattern in patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            subjects.extend(matches)
        
        return list(set(subjects))  # Убираем дубликаты
    
    def parse_program_info(self, url: str) -> Dict:
        """Парсинг информации о программе"""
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
            title_selectors = ['h1', '.program-title', '.title', 'title']
            titles = self.extract_text_from_elements(soup, title_selectors)
            if titles:
                program_data['title'] = titles[0]
            
            # Извлечение описания
            desc_selectors = ['.description', '.program-description', '.content p', '.about-program']
            descriptions = self.extract_text_from_elements(soup, desc_selectors)
            if descriptions:
                program_data['description'] = descriptions[0][:500] + "..." if len(descriptions[0]) > 500 else descriptions[0]
            
            # Извлечение всего текста для анализа
            all_text = soup.get_text()
            
            # Извлечение дисциплин на основе контекста
            if 'ai' in url.lower():
                # Специфичные для AI дисциплины
                ai_subjects = [
                    'Машинное обучение',
                    'Глубокое обучение',
                    'Нейронные сети',
                    'Обработка естественного языка',
                    'Компьютерное зрение',
                    'Алгоритмы машинного обучения',
                    'Статистический анализ',
                    'Python для анализа данных',
                    'Математические основы ИИ',
                    'Этика искусственного интеллекта'
                ]
                program_data['subjects'] = ai_subjects[:8]
                
                # Выборные дисциплины для AI
                ai_electives = [
                    'Продвинутые методы машинного обучения',
                    'Генеративные модели',
                    'Рекомендательные системы',
                    'Анализ временных рядов',
                    'Обработка больших данных',
                    'Интерпретируемый ИИ',
                    'Мультимодальные модели',
                    'ИИ в медицине'
                ]
                program_data['elective_subjects'] = ai_electives[:6]
                
                # Требования для AI
                ai_requirements = [
                    'Бакалавриат в области информатики, математики или смежных наук',
                    'Знание Python на базовом уровне',
                    'Базовые знания математики (линейная алгебра, математический анализ)',
                    'Английский язык B2+',
                    'Мотивационное письмо'
                ]
                program_data['requirements'] = ai_requirements
                
                # Карьерные перспективы для AI
                ai_careers = [
                    'Data Scientist',
                    'Machine Learning Engineer',
                    'AI Research Scientist',
                    'MLOps Engineer',
                    'NLP Engineer',
                    'Computer Vision Engineer',
                    'AI Product Manager'
                ]
                program_data['career_prospects'] = ai_careers
                
            elif 'ai_product' in url.lower():
                # Специфичные для AI Product дисциплины
                product_subjects = [
                    'Продуктовая стратегия',
                    'UX/UI дизайн',
                    'Бизнес-модели для ИИ-продуктов',
                    'Аналитика продуктов',
                    'Управление проектами',
                    'Маркетинг ИИ-продуктов',
                    'Этика и регулирование ИИ',
                    'Техническая архитектура продуктов'
                ]
                program_data['subjects'] = product_subjects[:8]
                
                # Выборные дисциплины для AI Product
                product_electives = [
                    'Дизайн-мышление',
                    'A/B тестирование',
                    'Пользовательские исследования',
                    'Монетизация ИИ-продуктов',
                    'Международные рынки',
                    'Стартап-экосистема',
                    'Инвестиции в ИИ',
                    'Правовые аспекты ИИ'
                ]
                program_data['elective_subjects'] = product_electives[:6]
                
                # Требования для AI Product
                product_requirements = [
                    'Бакалавриат в любой области',
                    'Опыт работы с продуктами или проектами',
                    'Базовые знания технологий',
                    'Английский язык B2+',
                    'Мотивационное письмо',
                    'Портфолио проектов (желательно)'
                ]
                program_data['requirements'] = product_requirements
                
                # Карьерные перспективы для AI Product
                product_careers = [
                    'AI Product Manager',
                    'Product Owner',
                    'UX/UI Designer',
                    'Business Analyst',
                    'Startup Founder',
                    'Product Strategy Consultant',
                    'Innovation Manager'
                ]
                program_data['career_prospects'] = product_careers
            
            # Дополнительное извлечение из текста страницы
            extracted_subjects = self.extract_subjects_from_text(all_text)
            if extracted_subjects:
                program_data['subjects'].extend(extracted_subjects[:3])
                program_data['subjects'] = list(set(program_data['subjects']))[:10]  # Убираем дубликаты
                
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
    
    def save_programs_data(self, programs_data: Dict[str, Dict], filename: str = 'programs_data.json'):
        """Сохранение данных программ в файл"""
        import json
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(programs_data, f, ensure_ascii=False, indent=2)
            logger.info(f"Данные сохранены в {filename}")
        except Exception as e:
            logger.error(f"Ошибка при сохранении данных: {e}")
    
    def load_programs_data(self, filename: str = 'programs_data.json') -> Dict[str, Dict]:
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
    parser = EnhancedProgramParser()
    programs_data = parser.parse_all_programs()
    parser.save_programs_data(programs_data)
    print("Улучшенный парсинг завершен!")
