import openai
import os
from typing import Dict, List, Optional
import logging
from config import OPENAI_API_KEY
from llama3_client import Llama3ClientSync
from data_manager import get_data_manager

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class AIAssistant:
    """ИИ-ассистент для анализа программ и генерации рекомендаций"""
    
    def __init__(self):
        self.llama3_client = None
        self.use_llama3 = False
        
        # Попытка подключения к Llama3 сервису с retry
        self._try_connect_llama3()
        
        # Fallback на OpenAI
        if OPENAI_API_KEY:
            openai.api_key = OPENAI_API_KEY
            logger.info("OpenAI API доступен как fallback")
        else:
            logger.warning("OPENAI_API_KEY не установлен. Используется только локальная логика.")
    
    def _try_connect_llama3(self, max_retries=3, delay=5):
        """Попытка подключения к Llama3 сервису с retry"""
        import time
        
        # Получаем URL из переменной окружения или используем дефолтный
        llama3_url = os.getenv("LLAMA3_SERVICE_URL", "http://localhost:8003")
        
        for attempt in range(max_retries):
            try:
                self.llama3_client = Llama3ClientSync(base_url=llama3_url)
                health_check = self.llama3_client.health_check()
                if health_check.get("status") == "healthy":
                    self.use_llama3 = True
                    logger.info("Llama3 сервис доступен, используем его для генерации")
                    return
                else:
                    logger.warning(f"Llama3 сервис недоступен (попытка {attempt + 1}/{max_retries})")
            except Exception as e:
                logger.warning(f"Не удалось подключиться к Llama3 сервису (попытка {attempt + 1}/{max_retries}): {e}")
            
            if attempt < max_retries - 1:
                logger.info(f"Повторная попытка подключения через {delay} секунд...")
                time.sleep(delay)
        
        logger.warning("Llama3 сервис недоступен после всех попыток, используем локальную логику")
        
        # Fallback на OpenAI
        if OPENAI_API_KEY:
            openai.api_key = OPENAI_API_KEY
            logger.info("OpenAI API доступен как fallback")
        else:
            logger.warning("OPENAI_API_KEY не установлен. Используется только локальная логика.")
    
    def analyze_programs(self, programs_data: Optional[Dict[str, Dict]] = None) -> str:
        """Анализ программ и создание сравнительной таблицы"""
        if programs_data is None:
            # Используем менеджер данных
            data_manager = get_data_manager()
            programs_data = data_manager.get_all_programs()
        
        if not programs_data:
            return "Данные о программах не найдены."
        
        analysis = "📊 **Сравнительный анализ магистерских программ ИТМО:**\n\n"
        
        for program_key, program_data in programs_data.items():
            analysis += f"🎓 **{program_data.get('title', program_key.upper())}**\n"
            
            if program_data.get('description'):
                analysis += f"📝 {program_data['description'][:200]}...\n"
            
            if program_data.get('subjects'):
                analysis += f"📚 Основные дисциплины: {', '.join(program_data['subjects'][:5])}\n"
            
            if program_data.get('elective_subjects'):
                analysis += f"🎯 Выборные дисциплины: {', '.join(program_data['elective_subjects'][:3])}\n"
            
            analysis += "\n"
        
        return analysis
    
    def get_program_recommendation(self, user_background: str, programs_data: Optional[Dict[str, Dict]] = None) -> str:
        """Получение рекомендации по выбору программы на основе бэкграунда пользователя"""
        if programs_data is None:
            # Используем менеджер данных
            data_manager = get_data_manager()
            programs_data = data_manager.get_all_programs()
        
        if not programs_data:
            return "Не удалось получить данные о программах для анализа."
        
        # Локальная логика рекомендаций
        background_lower = user_background.lower()
        
        ai_score = 0
        ai_product_score = 0
        
        # Анализ бэкграунда для AI программы
        if any(keyword in background_lower for keyword in ['машинное обучение', 'ml', 'нейронные сети', 'алгоритмы']):
            ai_score += 3
        if any(keyword in background_lower for keyword in ['python', 'программирование', 'код']):
            ai_score += 2
        if any(keyword in background_lower for keyword in ['математика', 'статистика', 'анализ данных']):
            ai_score += 2
        if any(keyword in background_lower for keyword in ['исследования', 'наука', 'академия']):
            ai_score += 1
        
        # Анализ бэкграунда для AI Product программы
        if any(keyword in background_lower for keyword in ['продукт', 'стартап', 'бизнес', 'менеджмент']):
            ai_product_score += 3
        if any(keyword in background_lower for keyword in ['дизайн', 'ux', 'ui', 'пользователи']):
            ai_product_score += 2
        if any(keyword in background_lower for keyword in ['проект', 'команда', 'лидерство']):
            ai_product_score += 2
        if any(keyword in background_lower for keyword in ['маркетинг', 'продажи', 'клиенты']):
            ai_product_score += 1
        
        recommendation = "🎯 **Рекомендация по выбору программы:**\n\n"
        
        if ai_score > ai_product_score:
            recommendation += "✅ **Рекомендуется программа 'Искусственный интеллект'**\n"
            recommendation += "Ваш бэкграунд больше подходит для технической направленности в области ИИ.\n"
        elif ai_product_score > ai_score:
            recommendation += "✅ **Рекомендуется программа 'AI Product'**\n"
            recommendation += "Ваш опыт лучше подходит для продуктовой разработки с применением ИИ.\n"
        else:
            recommendation += "🤔 **Обе программы подходят**\n"
            recommendation += "Рассмотрите обе программы, учитывая ваши карьерные цели.\n"
        
        recommendation += f"\n📊 Оценка совместимости:\n"
        recommendation += f"• Искусственный интеллект: {ai_score}/8 баллов\n"
        recommendation += f"• AI Product: {ai_product_score}/8 баллов\n"
        
        return recommendation
    
    def get_elective_recommendations(self, user_background: str, selected_program: str, programs_data: Dict[str, Dict]) -> str:
        """Рекомендации по выборным дисциплинам"""
        if selected_program not in programs_data:
            return "Программа не найдена в данных."
        
        program_data = programs_data[selected_program]
        elective_subjects = program_data.get('elective_subjects', [])
        
        if not elective_subjects:
            return "Информация о выборных дисциплинах недоступна."
        
        background_lower = user_background.lower()
        
        # Логика рекомендаций выборных дисциплин
        recommendations = []
        
        if selected_program == 'ai':
            if 'математика' in background_lower or 'статистика' in background_lower:
                recommendations.extend(['Продвинутая математика', 'Статистический анализ'])
            if 'программирование' in background_lower or 'python' in background_lower:
                recommendations.extend(['Глубокое обучение', 'Обработка естественного языка'])
            if 'исследования' in background_lower:
                recommendations.extend(['Научные методы в ИИ', 'Академическое письмо'])
        
        elif selected_program == 'ai_product':
            if 'бизнес' in background_lower or 'менеджмент' in background_lower:
                recommendations.extend(['Продуктовая стратегия', 'Бизнес-модели'])
            if 'дизайн' in background_lower or 'ux' in background_lower:
                recommendations.extend(['UX/UI для ИИ-продуктов', 'Дизайн-мышление'])
            if 'технологии' in background_lower:
                recommendations.extend(['Техническая архитектура', 'DevOps для ИИ'])
        
        # Если нет специфических рекомендаций, предлагаем общие
        if not recommendations:
            recommendations = elective_subjects[:3]
        
        result = f"📚 **Рекомендации по выборным дисциплинам для программы '{selected_program.upper()}':**\n\n"
        for i, rec in enumerate(recommendations, 1):
            result += f"{i}. {rec}\n"
        
        result += "\n💡 Выбор дисциплин зависит от ваших карьерных целей и текущих навыков."
        
        return result
    
    def answer_question(self, question: str, programs_data: Dict[str, Dict], user_background: str = "", conversation_history: Optional[List[Dict[str, str]]] = None) -> str:
        """Ответ на вопрос пользователя о программах"""
        question_lower = question.lower()
        
        # Если доступен Llama3, используем его для генерации ответов
        if self.use_llama3 and self.llama3_client:
            try:
                # Генерируем ответ с помощью Llama3 (контекст формируется на стороне сервиса)
                response = self.llama3_client.analyze_programs(
                    prompt=question,
                    user_background=user_background,
                    conversation_history=conversation_history
                )
                
                if response:
                    return response
                else:
                    logger.warning("Llama3 не смог сгенерировать ответ, используем локальную логику")
            except Exception as e:
                logger.error(f"Ошибка при использовании Llama3: {e}")
        
        # Fallback на локальную логику
        return self._answer_with_local_logic(question_lower, programs_data, user_background)
    
    def _format_programs_context(self, programs_data: Dict[str, Dict], user_background: str) -> str:
        """Форматирование контекста для Llama3"""
        context = "Информация о магистерских программах ИТМО:\n\n"
        
        # Список служебных полей, которые не являются программами
        service_fields = {'metadata'}
        
        for program_key, program_data in programs_data.items():
            # Пропускаем служебные поля
            if program_key in service_fields:
                continue
            # Основная информация
            context += f"🎓 Программа: {program_data.get('title', program_key.upper())}\n"
            context += f"🔗 URL: {program_data.get('url', 'Не указан')}\n"
            context += f"📝 Описание: {program_data.get('description', 'Описание не предоставлено')}\n"
            context += f"⏱️ Длительность: {program_data.get('duration', 'Не указана')}\n"
            context += f"📚 Язык обучения: {program_data.get('language', 'Не указан')}\n"
            context += f"🎯 Степень: {program_data.get('degree', 'Не указана')}\n"
            context += f"📋 Направление: {program_data.get('direction', 'Не указано')}\n"
            context += f"🏛️ Факультет: {program_data.get('faculty', 'Не указан')}\n"
            context += f"✅ Аккредитация: {'Есть' if program_data.get('has_accreditation', False) else 'Нет'}\n"
            context += f"🎖️ Военная подготовка: {'Есть' if program_data.get('military_training', False) else 'Нет'}\n\n"
            
            # Дисциплины
            subjects = program_data.get('subjects', [])
            if subjects:
                context += f"📖 Основные дисциплины ({len(subjects)} предметов):\n"
                for subject in subjects[:10]:  # Показываем первые 10 для краткости
                    context += f"  • {subject}\n"
                if len(subjects) > 10:
                    context += f"  ... и еще {len(subjects) - 10} дисциплин\n"
                context += "\n"
            
            # Выборные дисциплины
            elective_subjects = program_data.get('elective_subjects', [])
            if elective_subjects:
                context += f"🎯 Выборные дисциплины ({len(elective_subjects)} предметов):\n"
                for subject in elective_subjects[:10]:  # Показываем первые 10 для краткости
                    context += f"  • {subject}\n"
                if len(elective_subjects) > 10:
                    context += f"  ... и еще {len(elective_subjects) - 10} дисциплин\n"
                context += "\n"
            
            # Требования
            requirements = program_data.get('requirements', [])
            if requirements:
                context += f"📋 Требования для поступления:\n"
                for req in requirements:
                    context += f"  • {req}\n"
                context += "\n"
            
            # Карьерные перспективы
            career_prospects = program_data.get('career_prospects', [])
            if career_prospects:
                context += f"💼 Карьерные перспективы:\n"
                for career in career_prospects:
                    context += f"  • {career}\n"
                context += "\n"
            
            # Стоимость обучения
            education_cost = program_data.get('education_cost', {})
            if education_cost:
                rubles = education_cost.get('russian_rubles')
                if rubles:
                    context += f"💰 Стоимость обучения: {rubles:,} рублей в год\n\n"
            
            # Места для поступления
            admission_places = program_data.get('admission_places', {})
            if admission_places:
                context += f"🎫 Места для поступления:\n"
                context += f"  • Бюджетные места: {admission_places.get('budget', 0)}\n"
                context += f"  • Контрактные места: {admission_places.get('contract', 0)}\n"
                context += f"  • Целевые места: {admission_places.get('target', 0)}\n"
                context += f"  • Специальная квота: {admission_places.get('special_quota', 0)}\n\n"
            
            # Команда
            team_members = program_data.get('team_members', [])
            if team_members:
                context += f"👥 Команда программы:\n"
                for member in team_members:
                    first_name = member.get('first_name', '')
                    last_name = member.get('last_name', '')
                    if first_name or last_name:
                        context += f"  • {first_name} {last_name}\n"
                context += "\n"
            
            # Похожие программы
            similar_programs = program_data.get('similar_programs', [])
            if similar_programs:
                context += f"🔗 Похожие программы:\n"
                for program in similar_programs:
                    title = program.get('title', '')
                    if title:
                        context += f"  • {title}\n"
                context += "\n"
            
            # FAQ
            faq = program_data.get('faq', [])
            if faq:
                context += f"❓ Часто задаваемые вопросы:\n"
                for i, qa in enumerate(faq[:5], 1):  # Показываем первые 5 вопросов
                    if len(qa) >= 2:
                        question = qa[0]
                        answer = qa[1]
                        context += f"  {i}. Вопрос: {question}\n"
                        context += f"     Ответ: {answer[:200]}{'...' if len(answer) > 200 else ''}\n\n"
                if len(faq) > 5:
                    context += f"  ... и еще {len(faq) - 5} вопросов\n\n"
            
            # Дополнительная информация
            context += f"📅 Последнее обновление: {program_data.get('last_updated', 'Не указано')}\n"
            context += f"🔢 Код программы: {program_data.get('program_code', 'Не указан')}\n"
            context += f"🏷️ Slug программы: {program_data.get('program_slug', 'Не указан')}\n"
            
            context += "\n" + "="*80 + "\n\n"
        
        if user_background:
            context += f"👤 Бэкграунд пользователя: {user_background}\n\n"
        
        return context
    
    def _answer_with_local_logic(self, question_lower: str, programs_data: Dict[str, Dict], user_background: str) -> str:
        """Ответ с использованием локальной логики"""
        # Определение типа вопроса
        if any(keyword in question_lower for keyword in ['сравнить', 'разница', 'отличия']):
            return self.analyze_programs(programs_data)
        
        elif any(keyword in question_lower for keyword in ['рекомендация', 'подходит', 'выбрать']):
            return self.get_program_recommendation(user_background, programs_data)
        
        elif any(keyword in question_lower for keyword in ['выборные', 'элективные', 'дисциплины']):
            # Определяем программу из контекста
            if 'ai product' in question_lower or 'продукт' in question_lower:
                selected_program = 'ai_product'
            elif 'ai' in question_lower or 'искусственный интеллект' in question_lower:
                selected_program = 'ai'
            else:
                return "Пожалуйста, уточните, о какой программе идет речь (AI или AI Product)."
            
            return self.get_elective_recommendations(user_background, selected_program, programs_data)
        
        elif any(keyword in question_lower for keyword in ['требования', 'вступительные', 'поступить']):
            requirements_info = "📋 **Требования для поступления:**\n\n"
            for program_key, program_data in programs_data.items():
                requirements_info += f"🎓 **{program_data.get('title', program_key.upper())}:**\n"
                reqs = program_data.get('requirements', ['Информация о требованиях обновляется'])
                for req in reqs[:3]:
                    requirements_info += f"• {req}\n"
                requirements_info += "\n"
            return requirements_info
        
        elif any(keyword in question_lower for keyword in ['карьера', 'работа', 'профессии']):
            career_info = "💼 **Карьерные перспективы:**\n\n"
            for program_key, program_data in programs_data.items():
                career_info += f"🎓 **{program_data.get('title', program_key.upper())}:**\n"
                careers = program_data.get('career_prospects', ['Широкие возможности в IT-индустрии'])
                for career in careers[:3]:
                    career_info += f"• {career}\n"
                career_info += "\n"
            return career_info
        
        else:
            return ("🤖 Я могу помочь вам с вопросами о:\n"
                   "• Сравнении программ\n"
                   "• Рекомендациях по выбору\n"
                   "• Выборных дисциплинах\n"
                   "• Требованиях для поступления\n"
                   "• Карьерных перспективах\n\n"
                   "Пожалуйста, задайте более конкретный вопрос.")
