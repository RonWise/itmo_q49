#!/usr/bin/env python3
"""
Скрипт для парсинга данных о магистерских программах с сайта ИТМО
Запускается отдельно от основных сервисов проекта
"""

import sys
import os
import requests
import time
import re
import json
import subprocess
from bs4 import BeautifulSoup
from typing import Dict, List, Optional, Tuple
import logging
from datetime import datetime

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('parsing.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

# Конфигурация
PROGRAM_URLS = {
    'ai': 'https://abit.itmo.ru/program/master/ai',
    'ai_product': 'https://abit.itmo.ru/program/master/ai_product'
}
PARSING_DELAY = 2  # секунды между запросами
REQUEST_TIMEOUT = 30  # секунды таймаут для запросов

class ProgramParser:
    """Парсер для извлечения данных о магистерских программах с сайта ИТМО"""
    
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
    
    def extract_academic_plan_url(self, html_content: str) -> Optional[str]:
        """Извлечение ссылки на учебный план из HTML"""
        try:
            # Ищем поле academic_plan в JSON данных
            academic_plan_match = re.search(r'"academic_plan":\s*"([^"]*)"', html_content)
            if academic_plan_match:
                return academic_plan_match.group(1)
            return None
        except Exception as e:
            logger.error(f"Ошибка при извлечении ссылки на учебный план: {e}")
            return None
    
    def download_pdf(self, url: str, filename: str) -> bool:
        """Скачивание PDF файла"""
        try:
            logger.info(f"Скачивание PDF: {url}")
            response = self.session.get(url, timeout=REQUEST_TIMEOUT)
            response.raise_for_status()
            
            # Создаем директорию если не существует
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            with open(filename, 'wb') as f:
                f.write(response.content)
            
            logger.info(f"PDF сохранен: {filename} ({len(response.content)} байт)")
            return True
            
        except Exception as e:
            logger.error(f"Ошибка при скачивании PDF {url}: {e}")
            return False
    
    def extract_disciplines_from_pdf(self, pdf_filename: str) -> List[Dict[str, str]]:
        """Извлечение дисциплин из PDF файла с указанием семестра, зачетных единиц и часов"""
        disciplines = []
        
        try:
            # Используем pdftotext для правильного извлечения текста
            result = subprocess.run(['pdftotext', pdf_filename, '-'], capture_output=True, text=True)
            if result.returncode != 0:
                logger.error(f"Ошибка при извлечении текста из PDF {pdf_filename}: {result.stderr}")
                raise Exception(f"Не удалось извлечь текст из PDF {pdf_filename}")
            
            lines = result.stdout.split('\n')
            logger.info(f"Обработка PDF: {pdf_filename} ({len(lines)} строк)")
            
            i = 0
            while i < len(lines) - 6:
                # Ищем паттерн: цифра -> пустая строка -> название -> пустая строка -> цифра -> пустая строка -> цифра
                if (re.match(r'^\d+$', lines[i].strip()) and  # Семестр
                    lines[i+1].strip() == '' and  # Пустая строка
                    re.search(r'[А-Яа-я]', lines[i+2].strip()) and len(lines[i+2].strip()) > 10 and  # Название
                    lines[i+3].strip() == '' and  # Пустая строка
                    re.match(r'^\d+$', lines[i+4].strip()) and  # З.ед
                    lines[i+5].strip() == '' and  # Пустая строка
                    re.match(r'^\d+$', lines[i+6].strip())):  # Часы
                    
                    semester = lines[i].strip()
                    name = lines[i+2].strip()
                    credits = lines[i+4].strip()
                    hours = lines[i+6].strip()
                    
                    # Очищаем название дисциплины от лишних символов
                    clean_name = re.sub(r'[^\w\s\-–—,\.]', ' ', name)
                    clean_name = re.sub(r'\s+', ' ', clean_name).strip()
                    
                    if len(clean_name) > 5:  # Минимальная длина названия
                        disciplines.append({
                            'semester': semester,
                            'name': clean_name,
                            'credits': credits,
                            'hours': hours
                        })
                    
                    i += 7  # Переходим к следующей дисциплине
                    continue
                
                i += 1
            
            logger.info(f"Извлечено {len(disciplines)} дисциплин из PDF")
            return disciplines
                
        except Exception as e:
            logger.error(f"Ошибка при извлечении дисциплин из PDF {pdf_filename}: {e}")
            raise  # Прерываем выполнение при ошибке
    
    def extract_additional_info(self, json_data: Dict, html_content: str) -> Dict:
        """Извлечение дополнительной информации из JSON и HTML"""
        additional_info = {}
        
        try:
            # === ИНФОРМАЦИЯ ИЗ JSONPROGRAM ===
            
            # Информация о руководителе программы
            if 'supervisor' in json_data and isinstance(json_data['supervisor'], dict):
                supervisor = json_data['supervisor']
                supervisor_info = {}
                if supervisor.get('phone'):
                    supervisor_info['phone'] = supervisor['phone']
                if supervisor.get('email'):
                    supervisor_info['email'] = supervisor['email']
                if supervisor.get('id'):
                    supervisor_info['id'] = supervisor['id']
                if supervisor_info:
                    additional_info['supervisor'] = supervisor_info
            
            # Социальные сети
            if 'social' in json_data and isinstance(json_data['social'], dict):
                social = json_data['social']
                social_info = {}
                if social.get('vk'):
                    social_info['vk'] = social['vk']
                if social.get('site'):
                    social_info['website'] = social['site']
                if social.get('tg'):
                    social_info['telegram'] = social['tg']
                if social_info:
                    additional_info['social_links'] = social_info
            
            # Достижения
            if 'achievements' in json_data and isinstance(json_data['achievements'], list):
                achievements = []
                for achievement in json_data['achievements']:
                    if isinstance(achievement, dict):
                        achievement_info = {}
                        if achievement.get('text'):
                            achievement_info['text'] = achievement['text']
                        if achievement.get('link'):
                            achievement_info['link'] = achievement['link']
                        if achievement_info:
                            achievements.append(achievement_info)
                if achievements:
                    additional_info['achievements'] = achievements
            
            # Комментарии выпускников
            if 'comments' in json_data and isinstance(json_data['comments'], list):
                comments = []
                for comment in json_data['comments']:
                    if isinstance(comment, dict):
                        comment_info = {}
                        if comment.get('fullName'):
                            comment_info['name'] = comment['fullName']
                        if comment.get('year'):
                            comment_info['year'] = comment['year']
                        if comment.get('message'):
                            comment_info['message'] = comment['message']
                        if comment.get('photo'):
                            comment_info['photo'] = comment['photo']
                        if comment_info:
                            comments.append(comment_info)
                if comments:
                    additional_info['graduate_comments'] = comments
            
            # Изображения карьеры и партнеров
            if 'careersImages' in json_data and isinstance(json_data['careersImages'], list):
                additional_info['career_images'] = json_data['careersImages']
            
            if 'partnersImages' in json_data and isinstance(json_data['partnersImages'], list):
                additional_info['partner_images'] = json_data['partnersImages']
            
            # Иностранные связи
            if 'foreign' in json_data and isinstance(json_data['foreign'], dict):
                foreign = json_data['foreign']
                foreign_info = {}
                if foreign.get('teamIds') and isinstance(foreign['teamIds'], list):
                    foreign_info['team_ids'] = foreign['teamIds']
                if foreign.get('similarProgramsIds') and isinstance(foreign['similarProgramsIds'], list):
                    foreign_info['similar_programs'] = foreign['similarProgramsIds']
                if foreign_info:
                    additional_info['foreign_connections'] = foreign_info
            
            # === ИНФОРМАЦИЯ ИЗ ОСНОВНОГО JSON ===
            
            # Стоимость обучения
            cost_match = re.search(r'"educationCost":\s*\{[^}]*"russian":\s*(\d+)', html_content)
            if cost_match:
                try:
                    cost = int(cost_match.group(1))
                    if cost > 0:
                        additional_info['education_cost'] = {
                            'russian_rubles': cost
                        }
                except (ValueError, TypeError):
                    pass
            
            # Сроки обучения
            study_match = re.search(r'"study":\s*\{[^}]*"period":\s*"([^"]*)"', html_content)
            if study_match:
                period = study_match.group(1)
                if period:
                    additional_info['study_period'] = period
            
            # Язык обучения
            language_match = re.search(r'"language":\s*"([^"]*)"', html_content)
            if language_match:
                language = language_match.group(1)
                if language:
                    additional_info['language'] = language
            
            # Военная подготовка
            military_match = re.search(r'"isMilitary":\s*(true|false)', html_content)
            if military_match:
                additional_info['military_training'] = military_match.group(1) == 'true'
            
            # Степень
            degree_match = re.search(r'"degree":\s*"([^"]*)"', html_content)
            if degree_match:
                degree = degree_match.group(1)
                if degree:
                    additional_info['degree'] = degree
            
            # Направление подготовки
            direction_match = re.search(r'"direction_of_education":\s*"([^"]*)"', html_content)
            if direction_match:
                direction = direction_match.group(1)
                if direction:
                    additional_info['direction'] = direction
            
            # Код программы
            code_match = re.search(r'"code":\s*"([^"]*)"', html_content)
            if code_match:
                code = code_match.group(1)
                if code:
                    additional_info['program_code'] = code
            
            # Слаг программы
            slug_match = re.search(r'"slug":\s*"([^"]*)"', html_content)
            if slug_match:
                slug = slug_match.group(1)
                if slug:
                    additional_info['program_slug'] = slug
            
            # Аккредитация
            accreditation_match = re.search(r'"hasAccreditation":\s*(true|false)', html_content)
            if accreditation_match:
                additional_info['has_accreditation'] = accreditation_match.group(1) == 'true'
            
            # Количество мест (из admission_quotas)
            quotas_match = re.search(r'"admission_quotas":\s*\{[^}]*\}', html_content)
            if quotas_match:
                quotas_data = quotas_match.group(0)
                places_info = {}
                
                # Бюджетные места
                budget_match = re.search(r'"budget":\s*(\d+)', quotas_data)
                if budget_match:
                    try:
                        places_info['budget'] = int(budget_match.group(1))
                    except (ValueError, TypeError):
                        pass
                
                # Контрактные места
                contract_match = re.search(r'"contract":\s*(\d+)', quotas_data)
                if contract_match:
                    try:
                        places_info['contract'] = int(contract_match.group(1))
                    except (ValueError, TypeError):
                        pass
                
                # Целевые места
                target_match = re.search(r'"target_reception":\s*(\d+)', quotas_data)
                if target_match:
                    try:
                        places_info['target'] = int(target_match.group(1))
                    except (ValueError, TypeError):
                        pass
                
                # Специальная квота
                special_match = re.search(r'"special_quota":\s*(\d+)', quotas_data)
                if special_match:
                    try:
                        places_info['special_quota'] = int(special_match.group(1))
                    except (ValueError, TypeError):
                        pass
                
                if places_info:
                    additional_info['admission_places'] = places_info
            
            # Факультет
            faculties_match = re.search(r'"faculties":\s*\[(.*?)\]', html_content, re.DOTALL)
            if faculties_match:
                faculties_data = faculties_match.group(1)
                faculty_title_matches = re.findall(r'"title":\s*"([^"]*)"', faculties_data)
                if faculty_title_matches:
                    additional_info['faculty'] = faculty_title_matches[0]
            
            # Похожие программы
            similar_programs_match = re.search(r'"similarPrograms":\s*\[(.*?)\]', html_content, re.DOTALL)
            if similar_programs_match:
                similar_data = similar_programs_match.group(1)
                similar_programs = []
                title_matches = re.findall(r'"title":\s*"([^"]*)"', similar_data)
                for title in title_matches:
                    if title:
                        similar_programs.append({'title': title})
                if similar_programs:
                    additional_info['similar_programs'] = similar_programs
            
            # Команда (если есть в основном JSON)
            team_match = re.search(r'"team":\s*\[(.*?)\]', html_content, re.DOTALL)
            if team_match:
                team_data = team_match.group(1)
                team_members = []
                # Ищем информацию о членах команды
                name_matches = re.findall(r'"firstName":"([^"]*)"\s*,\s*"lastName":"([^"]*)"', team_data)
                for first_name, last_name in name_matches:
                    if first_name and last_name:
                        team_members.append({
                            'first_name': first_name,
                            'last_name': last_name
                        })
                if team_members:
                    additional_info['team_members'] = team_members
            
            logger.info(f"Извлечено {len(additional_info)} дополнительных полей информации")
            
        except Exception as e:
            logger.error(f"Ошибка при извлечении дополнительной информации: {e}")
        
        return additional_info
    
    def extract_subjects_from_text(self, text: str, program_type: str) -> List[str]:
        """Извлечение дисциплин из текста на основе ключевых слов"""
        subjects = []
        text_lower = text.lower()
        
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
        """Извлечение требований из текста"""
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
        """Парсинг информации о программе с реальными данными из PDF"""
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
            'faq': [],
            'last_updated': datetime.now().isoformat()
        }
        
        try:
            # Извлечение названия программы
            title_elem = soup.find('title')
            if title_elem:
                program_data['title'] = title_elem.get_text(strip=True)
            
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
            
            # ИЗВЛЕЧЕНИЕ РЕАЛЬНЫХ ДИСЦИПЛИН ИЗ PDF
            academic_plan_url = self.extract_academic_plan_url(content)
            if academic_plan_url:
                pdf_filename = f"data/{program_type}_academic_plan.pdf"
                
                # Скачиваем PDF файл
                if self.download_pdf(academic_plan_url, pdf_filename):
                    # Извлекаем дисциплины из PDF
                    disciplines = self.extract_disciplines_from_pdf(pdf_filename)
                    
                    if disciplines:
                        # Заменяем сгенерированные дисциплины на реальные с правильным форматом
                        program_data['subjects'] = [f"{d['semester']} семестр: {d['name']} ({d['credits']} з.ед, {d['hours']} ч.)" for d in disciplines]
                        
                        # Для выборных дисциплин берем дисциплины из 3-4 семестров (обычно это выборные)
                        elective_disciplines = [d for d in disciplines if d['semester'] in ['3', '4']]
                        if elective_disciplines:
                            program_data['elective_subjects'] = [f"{d['semester']} семестр: {d['name']} ({d['credits']} з.ед, {d['hours']} ч.)" for d in elective_disciplines]
                        else:
                            program_data['elective_subjects'] = []
                        
                        logger.info(f"Извлечено {len(disciplines)} реальных дисциплин из PDF для {program_type}")
                    else:
                        logger.error(f"Не удалось извлечь дисциплины из PDF для {program_type}")
                        raise Exception(f"Не удалось извлечь дисциплины из PDF для {program_type}")
                else:
                    logger.error(f"Не удалось скачать PDF для {program_type}")
                    raise Exception(f"Не удалось скачать PDF для {program_type}")
            else:
                logger.error(f"Не найдена ссылка на учебный план для {program_type}")
                raise Exception(f"Не найдена ссылка на учебный план для {program_type}")
            
            # Извлечение требований
            full_text = soup.get_text()
            requirements = self.extract_requirements_from_text(full_text, program_type)
            program_data['requirements'] = requirements
            
            # Извлечение дополнительной информации
            additional_info = self.extract_additional_info(json_data, content)
            program_data.update(additional_info)
            
            logger.info(f"Успешно извлечены данные для {program_type}: {len(program_data['subjects'])} дисциплин, {len(requirements)} требований")
            
        except Exception as e:
            logger.error(f"Ошибка при парсинге {url}: {e}")
            raise  # Прерываем выполнение при ошибке
        
        return program_data
    
    def parse_all_programs(self) -> Dict[str, Dict]:
        """Парсинг всех программ"""
        programs_data = {
            'metadata': {
                'parsed_at': datetime.now().isoformat(),
                'total_programs': len(PROGRAM_URLS),
                'parser_version': '3.0',
                'pdf_parser': 'pdftotext',
                'data_source': 'real_pdf_data'
            }
        }
        
        for program_key, url in PROGRAM_URLS.items():
            logger.info(f"Парсинг программы: {program_key}")
            program_data = self.parse_program_info(url)
            programs_data[program_key] = program_data
            
            # Задержка между запросами
            time.sleep(PARSING_DELAY)
        
        return programs_data
    
    def save_programs_data(self, programs_data: Dict[str, Dict], filename: str = 'data/programs_data.json'):
        """Сохранение данных программ в файл"""
        try:
            # Создаем директорию если не существует
            os.makedirs(os.path.dirname(filename), exist_ok=True)
            
            # Создаем резервную копию существующего файла
            if os.path.exists(filename):
                backup_filename = f"{filename}.backup"
                os.rename(filename, backup_filename)
                logger.info(f"Создана резервная копия: {backup_filename}")
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(programs_data, f, ensure_ascii=False, indent=2)
            logger.info(f"Данные сохранены в {filename}")
            
        except Exception as e:
            logger.error(f"Ошибка при сохранении данных: {e}")
            raise

def main():
    """Основная функция для запуска парсинга"""
    logger.info("Запуск парсинга программ ИТМО")
    
    try:
        parser = ProgramParser()
        programs_data = parser.parse_all_programs()
        parser.save_programs_data(programs_data)
        
        logger.info("Парсинг успешно завершен!")
        
        # Выводим краткую статистику
        total_subjects = sum(len(prog.get('subjects', [])) for key, prog in programs_data.items() if key != 'metadata')
        total_elective = sum(len(prog.get('elective_subjects', [])) for key, prog in programs_data.items() if key != 'metadata')
        total_careers = sum(len(prog.get('career_prospects', [])) for key, prog in programs_data.items() if key != 'metadata')
        total_achievements = sum(len(prog.get('achievements', [])) for key, prog in programs_data.items() if key != 'metadata')
        total_comments = sum(len(prog.get('graduate_comments', [])) for key, prog in programs_data.items() if key != 'metadata')
        
        print(f"\n📊 Статистика парсинга:")
        print(f"   Программ обработано: {programs_data['metadata']['total_programs']}")
        print(f"   Всего дисциплин найдено: {total_subjects}")
        print(f"   Выборных дисциплин: {total_elective}")
        print(f"   Карьерных позиций: {total_careers}")
        print(f"   Достижений: {total_achievements}")
        print(f"   Отзывов выпускников: {total_comments}")
        print(f"   Время парсинга: {programs_data['metadata']['parsed_at']}")
        print(f"   Источник данных: Реальные учебные планы из PDF")
        
        # Показываем дополнительную информацию по каждой программе
        print(f"\n📋 ДОПОЛНИТЕЛЬНАЯ ИНФОРМАЦИЯ:")
        for key, prog in programs_data.items():
            if key != 'metadata':
                print(f"\n   {prog.get('title', key.upper())}:")
                if 'education_cost' in prog:
                    cost = prog['education_cost'].get('russian_rubles', 'не указана')
                    print(f"     💰 Стоимость: {cost} руб.")
                if 'admission_places' in prog:
                    places = prog['admission_places']
                    if places.get('budget'):
                        print(f"     🎓 Бюджетных мест: {places['budget']}")
                    if places.get('contract'):
                        print(f"     📝 Контрактных мест: {places['contract']}")
                    if places.get('target'):
                        print(f"     🎯 Целевых мест: {places['target']}")
                if 'supervisor' in prog:
                    supervisor = prog['supervisor']
                    print(f"     👤 Руководитель: {supervisor.get('email', 'не указан')}")
                if 'social_links' in prog:
                    social = prog['social_links']
                    if social.get('telegram'):
                        print(f"     📱 Telegram: {social['telegram']}")
                if 'direction' in prog:
                    print(f"     🎯 Направление: {prog['direction']}")
                if 'faculty' in prog:
                    print(f"     🏛️ Факультет: {prog['faculty']}")
        
    except Exception as e:
        logger.error(f"Критическая ошибка при парсинге: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
