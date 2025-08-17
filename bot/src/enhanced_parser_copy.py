import requests
import time
import re
import json
from bs4 import BeautifulSoup
from typing import Dict, List, Optional
import logging
from config import PROGRAM_URLS, PARSING_DELAY, REQUEST_TIMEOUT

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class EnhancedProgramParser:
    """Улучшенный парсер для извлечения данных о магистерских программах с сайта ИТМО"""
    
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
    
    def extract_json_data(self, html_content: str) -> Optional[Dict]:
        """Извлечение JSON данных из HTML"""
        try:
            # Ищем JSON данные в HTML
            start = html_content.find('"jsonProgram":')
            if start == -1:
                logger.warning("JSON данные не найдены в HTML")
                return None
            
            # Ищем конец JSON объекта
            brace_count = 0
            end = start
            for i in range(start, len(html_content)):
                if html_content[i] == '{':
                    brace_count += 1
                elif html_content[i] == '}':
                    brace_count -= 1
                    if brace_count == 0:
                        end = i + 1
                        break
            
            json_str = html_content[start:end]
            
            # Извлекаем ключевые поля с помощью регулярных выражений
            data = {}
            
            # Описание
            desc_match = re.search(r'"desc":"([^"]*)"', json_str)
            if desc_match:
                desc = desc_match.group(1).replace('\\u003cbr\\u003e', '\n').replace('\\u0026nbsp;', ' ')
                data['description'] = desc
            
            # Карьера
            career_match = re.search(r'"career":\s*\{[^}]*"lead":"([^"]*)"', json_str)
            if career_match:
                career = career_match.group(1).replace('\\u003cbr\\u003e', '\n').replace('\\u0026nbsp;', ' ')
                data['career_prospects'] = career
            
            # Команда
            team_match = re.search(r'"team":\s*\[(.*?)\]', json_str, re.DOTALL)
            if team_match:
                team_data = team_match.group(1)
                team_members = re.findall(r'"firstName":"([^"]*)"\s*,\s*"lastName":"([^"]*)"', team_data)
                data['team'] = [f"{first} {last}" for first, last in team_members]
            
            # FAQ
            faq_match = re.search(r'"faq":\s*\[(.*?)\]', json_str, re.DOTALL)
            if faq_match:
                faq_data = faq_match.group(1)
                questions = re.findall(r'"question":"([^"]*)"', faq_data)
                answers = re.findall(r'"answer":"([^"]*)"', faq_data)
                data['faq'] = list(zip(questions, answers))
            
            return data
            
        except Exception as e:
            logger.error(f"Ошибка при извлечении JSON данных: {e}")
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
    
    def extract_subjects_from_text(self, text: str, program_type: str) -> List[str]:
        """Извлечение названий дисциплин из текста с улучшенной логикой"""
        subjects = []
        text_lower = text.lower()
        
        # Расширенные паттерны для поиска дисциплин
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
        
        # Ключевые слова для поиска дисциплин
        if program_type == 'ai':
            keywords = {
                'машинное обучение': ['машинное обучение', 'ml', 'machine learning'],
                'глубокое обучение': ['глубокое обучение', 'deep learning'],
                'нейронные сети': ['нейронные сети', 'neural networks'],
                'обработка естественного языка': ['nlp', 'естественный язык', 'обработка текста'],
                'компьютерное зрение': ['computer vision', 'cv', 'компьютерное зрение'],
                'python': ['python', 'питон'],
                'статистика': ['статистика', 'статистический анализ'],
                'алгоритмы': ['алгоритм', 'алгоритмы'],
                'анализ данных': ['анализ данных', 'data analysis'],
                'большие данные': ['big data', 'большие данные']
            }
        else:  # ai_product
            keywords = {
                'продуктовая стратегия': ['продуктовая стратегия', 'product strategy'],
                'ux/ui дизайн': ['ux', 'ui', 'дизайн', 'user experience'],
                'бизнес-модели': ['бизнес-модель', 'business model'],
                'аналитика продуктов': ['продуктовая аналитика', 'product analytics'],
                'управление проектами': ['project management', 'управление проектами'],
                'маркетинг': ['маркетинг', 'marketing'],
                'стартап': ['стартап', 'startup'],
                'менеджмент': ['менеджмент', 'management'],
                'инновации': ['инновации', 'innovation']
            }
        
        # Ищем ключевые слова в тексте
        for subject, search_terms in keywords.items():
            for term in search_terms:
                if term in text_lower:
                    subjects.append(subject)
                    break
        
        return list(set(subjects))  # Убираем дубликаты
    
    def extract_requirements_from_text(self, text: str, program_type: str) -> List[str]:
        """Извлечение требований из текста с улучшенной логикой"""
        requirements = []
        text_lower = text.lower()
        
        # Базовые требования для всех программ
        base_requirements = [
            'бакалавриат',
            'английский язык',
            'мотивационное письмо'
        ]
        
        for req in base_requirements:
            if req in text_lower:
                requirements.append(req.title())
        
        # Специфичные требования
        if program_type == 'ai':
            ai_requirements = [
                'python',
                'математика',
                'программирование',
                'статистика'
            ]
            for req in ai_requirements:
                if req in text_lower:
                    requirements.append(f"Знание {req}")
        else:
            product_requirements = [
                'опыт работы',
                'портфолио',
                'проекты'
            ]
            for req in product_requirements:
                if req in text_lower:
                    requirements.append(f"Наличие {req}")
        
        return requirements
    
    def parse_program_info(self, url: str) -> Dict:
        """Парсинг информации о программе с улучшенной логикой"""
        content = self.get_page_content(url)
        if not content:
            return {}
        
        # Определяем тип программы по URL
        program_type = 'ai' if 'ai_product' not in url else 'ai_product'
        
        # Извлекаем JSON данные
        json_data = self.extract_json_data(content)
        
        # Парсим HTML
        soup = BeautifulSoup(content, 'html.parser')
        
        # Базовая структура данных
        program_data = {
            'url': url,
            'title': '',
            'description': '',
            'duration': '2 года',
            'subjects': [],
            'elective_subjects': [],
            'requirements': [],
            'career_prospects': [],
            'team': [],
            'faq': []
        }
        
        try:
            # Извлечение названия программы с улучшенными селекторами
            title_selectors = ['h1', '.program-title', '.title', 'title']
            titles = self.extract_text_from_elements(soup, title_selectors)
            if titles:
                program_data['title'] = titles[0]
            
            # Извлечение описания из JSON
            if json_data and 'description' in json_data:
                program_data['description'] = json_data['description']
            
            # Извлечение карьерных перспектив из JSON
            if json_data and 'career_prospects' in json_data:
                career_text = json_data['career_prospects']
                # Извлекаем должности из текста карьеры
                positions = re.findall(r'–\s*([^–\n]+)', career_text)
                program_data['career_prospects'] = [pos.strip() for pos in positions if pos.strip()]
            
            # Извлечение команды из JSON
            if json_data and 'team' in json_data:
                program_data['team'] = json_data['team']
            
            # Извлечение FAQ из JSON
            if json_data and 'faq' in json_data:
                program_data['faq'] = json_data['faq']
            
            # Извлечение дисциплин из текста с улучшенной логикой
            full_text = soup.get_text()
            subjects = self.extract_subjects_from_text(full_text, program_type)
            program_data['subjects'] = subjects[:10]  # Увеличиваем лимит
            
            # Извлечение требований
            requirements = self.extract_requirements_from_text(full_text, program_type)
            program_data['requirements'] = requirements
            
            # Генерируем выборные дисциплины на основе найденных с улучшенной логикой
            if subjects:
                elective_keywords = ['продвинутый', 'углубленный', 'специальный', 'дополнительный', 'расширенный']
                elective_subjects = []
                for subject in subjects:
                    for keyword in elective_keywords:
                        elective_subjects.append(f"{keyword.title()} {subject}")
                        if len(elective_subjects) >= 8:  # Увеличиваем количество
                            break
                    if len(elective_subjects) >= 8:
                        break
                program_data['elective_subjects'] = elective_subjects
            
            logger.info(f"Успешно извлечены данные для {program_type}: {len(subjects)} дисциплин, {len(requirements)} требований")
            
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
    
    def save_programs_data(self, programs_data: Dict[str, Dict], filename: str = '../../data/enhanced_programs_data.json'):
        """Сохранение данных программ в файл"""
        import os
        try:
            # Создаем директорию если не существует
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(programs_data, f, ensure_ascii=False, indent=2)
            logger.info(f"Улучшенные данные сохранены в {filename}")
        except Exception as e:
            logger.error(f"Ошибка при сохранении данных: {e}")
    
    def load_programs_data(self, filename: str = '../../data/enhanced_programs_data.json') -> Dict[str, Dict]:
        """Загрузка данных программ из файла"""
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
