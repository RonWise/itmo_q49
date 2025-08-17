import logging
import re
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from typing import Dict, List
import json

from config import TELEGRAM_TOKEN, MAX_MESSAGE_LENGTH
from data_manager import get_data_manager
from ai_assistant import AIAssistant

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

class ITMOAdmissionsBot:
    """Telegram-бот для помощи абитуриентам магистратуры ИТМО"""
    
    def __init__(self):
        self.ai_assistant = AIAssistant()
        self.data_manager = get_data_manager()
        self.user_sessions = {}  # Хранение сессий пользователей
        
        # Загрузка данных программ
        self.load_programs_data()
    
    def clean_markdown_text(self, text: str) -> str:
        """Очистка текста от проблемных Markdown символов"""
        # Экранируем символы, которые могут вызвать проблемы в Markdown
        text = re.sub(r'([_*[\]()~`>#+=|{}.!-])', r'\\\1', text)
        
        # Убираем множественные экранирования
        text = re.sub(r'\\\\([_*[\]()~`>#+=|{}.!-])', r'\\\1', text)
        
        # Обрабатываем специальные случаи
        text = text.replace('\\*\\*', '**')  # Восстанавливаем жирный текст
        text = text.replace('\\_\\_', '__')  # Восстанавливаем подчеркивание
        
        return text
    
    def load_programs_data(self):
        """Загрузка данных о программах"""
        try:
            if not self.data_manager.load_data():
                logger.error("Не удалось загрузить данные программ")
                self.programs_data = {}
            else:
                self.programs_data = self.data_manager.get_all_programs()
                logger.info(f"Загружены данные для {len(self.programs_data)} программ")
        except Exception as e:
            logger.error(f"Ошибка при загрузке данных программ: {e}")
            self.programs_data = {}
    
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /start"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        
        # Инициализация сессии пользователя
        self.user_sessions[user_id] = {
            'background': '',
            'current_program': None,
            'conversation_history': []
        }
        
        welcome_message = (
            f"👋 Привет, {user_name}!\n\n"
            "🎓 Я помогу тебе выбрать подходящую магистерскую программу ИТМО:\n"
            "• Искусственный интеллект\n"
            "• AI Product\n\n"
            "📋 Что я умею:\n"
            "• Сравнивать программы\n"
            "• Помогать с выбором дисциплин\n"
            "• Отвечать на вопросы о поступлении\n\n"
            "💡 Выберите действие или задайте вопрос!"
        )
        
        keyboard = [
            [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")],
            [InlineKeyboardButton("📚 Выборные дисциплины", callback_data="electives")],
            [InlineKeyboardButton("📋 Требования", callback_data="requirements")],
            [InlineKeyboardButton("💰 Стоимость обучения", callback_data="cost")],
            [InlineKeyboardButton("💼 Карьерные перспективы", callback_data="career")],
            [InlineKeyboardButton("📝 Рассказать о себе", callback_data="background")],
            [InlineKeyboardButton("❓ Помощь", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = (
            "🤖 **Помощь по использованию бота:**\n\n"
            "**Доступные команды:**\n"
            "📋 /start - Начать работу с ботом\n"
            "📋 /menu - Главное меню с кнопками\n"
            "📋 /help - Показать эту справку\n"
            "📋 /background - Рассказать о своем бэкграунде\n"
            "📋 /compare - Сравнить программы\n"
            "📋 /electives - Выборные дисциплины\n"
            "📋 /requirements - Требования для поступления\n"
            "📋 /cost - Стоимость обучения\n"
            "📋 /career - Карьерные перспективы\n\n"
            "**Примеры вопросов:**\n"
            "• 'Расскажи о программе Искусственный интеллект'\n"
            "• 'Какие выборные дисциплины есть в AI Product?'\n"
            "• 'Какие требования для поступления?'\n"
            "• 'Что лучше выбрать с моим бэкграундом?'\n"
            "• 'Сколько стоит обучение?'\n"
            "• 'Какие карьерные перспективы?'\n\n"
            "💡 Используйте кнопки или команды для быстрого доступа к функциям!"
        )
        
        # Добавляем кнопки для быстрого доступа
        keyboard = [
            [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")],
            [InlineKeyboardButton("💰 Стоимость обучения", callback_data="cost")],
            [InlineKeyboardButton("💼 Карьерные перспективы", callback_data="career")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(help_text, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def background_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /background"""
        user_id = update.effective_user.id
        
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                'background': '',
                'current_program': None,
                'conversation_history': []
            }
        
        background_text = (
            "📝 **Расскажите о своем бэкграунде:**\n\n"
            "Это поможет мне дать более точные рекомендации.\n\n"
            "**Что можно указать:**\n"
            "• Образование (бакалавриат, специальность)\n"
            "• Опыт работы\n"
            "• Навыки программирования\n"
            "• Интересы в области ИИ/продуктов\n"
            "• Карьерные цели\n\n"
            "💡 Например: 'Бакалавр информатики, знаю Python, интересуюсь машинным обучением'"
        )
        
        await update.message.reply_text(background_text, parse_mode='Markdown')
    
    async def compare_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /compare"""
        response = self.ai_assistant.analyze_programs(self.programs_data)
        await self.send_response(update, response, show_menu_button=True)
    

    
    async def electives_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /electives"""
        response = (
            "📚 **Выборные дисциплины:**\n\n"
            "Укажите, о какой программе вы хотите узнать:\n"
            "• AI (Искусственный интеллект)\n"
            "• AI Product\n\n"
            "Или напишите: 'выборные дисциплины AI'"
        )
        await update.message.reply_text(response, parse_mode='Markdown')
    
    async def requirements_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /requirements"""
        response = self.ai_assistant.answer_question("требования", self.programs_data)
        await self.send_response(update, response, show_menu_button=True)
    
    async def cost_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /cost"""
        response = self.ai_assistant.answer_question("стоимость обучения", self.programs_data)
        await self.send_response(update, response, show_menu_button=True)
    
    async def career_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /career"""
        response = self.ai_assistant.answer_question("карьерные перспективы", self.programs_data)
        await self.send_response(update, response, show_menu_button=True)
    
    async def menu_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /menu - показать главное меню"""
        user_id = update.effective_user.id
        user_name = update.effective_user.first_name
        
        # Инициализация сессии пользователя
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                'background': '',
                'current_program': None,
                'conversation_history': []
            }
        
        menu_message = (
            f"🎓 **Главное меню - {user_name}**\n\n"
            "Выберите действие:"
        )
        
        keyboard = [
            [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")],
            [InlineKeyboardButton("📚 Выборные дисциплины", callback_data="electives")],
            [InlineKeyboardButton("📋 Требования", callback_data="requirements")],
            [InlineKeyboardButton("💰 Стоимость обучения", callback_data="cost")],
            [InlineKeyboardButton("💼 Карьерные перспективы", callback_data="career")],
            [InlineKeyboardButton("📝 Рассказать о себе", callback_data="background")],
            [InlineKeyboardButton("❓ Помощь", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(menu_message, reply_markup=reply_markup, parse_mode='Markdown')
    
    async def handle_message(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик текстовых сообщений"""
        user_id = update.effective_user.id
        message_text = update.message.text
        
        # Инициализация сессии если нужно
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                'background': '',
                'current_program': None,
                'conversation_history': []
            }
        
        # Проверяем, не является ли это вводом бэкграунда
        # Бэкграунд должен быть длинным и содержать информацию о себе
        background_keywords = ['бакалавр', 'студент', 'опыт', 'работаю', 'программирую', 'знаю', 'изучал', 'закончил', 'образование']
        is_background_input = (
            not self.user_sessions[user_id]['background'] and 
            len(message_text) > 30 and 
            any(keyword in message_text.lower() for keyword in background_keywords)
        )
        
        if is_background_input:
            self.user_sessions[user_id]['background'] = message_text
            response = (
                "✅ Спасибо! Ваш бэкграунд сохранен.\n\n"
                "Теперь я смогу давать более точные ответы на ваши вопросы.\n"
                "Задайте любой вопрос о программах!"
            )
            await update.message.reply_text(response)
            return
        
        # Получаем ответ от ИИ-ассистента
        try:
            user_background = self.user_sessions[user_id].get('background', '')
            conversation_history = self.user_sessions[user_id].get('conversation_history', [])
            
            response = self.ai_assistant.answer_question(
                message_text, 
                self.programs_data, 
                user_background,
                conversation_history
            )
            
            # Сохраняем в историю
            self.user_sessions[user_id]['conversation_history'].append({
                'question': message_text,
                'answer': response
            })
            
            # Ограничиваем историю
            if len(self.user_sessions[user_id]['conversation_history']) > 10:
                self.user_sessions[user_id]['conversation_history'] = \
                    self.user_sessions[user_id]['conversation_history'][-10:]
            
            # Отправляем ответ
            await self.send_response(update, response, show_menu_button=True)
            
        except Exception as e:
            logger.error(f"Ошибка при обработке сообщения: {e}")
            await update.message.reply_text(
                "😔 Извините, произошла ошибка. Попробуйте переформулировать вопрос."
            )
    
    async def handle_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик callback-запросов от inline кнопок"""
        query = update.callback_query
        await query.answer()
        
        user_id = query.from_user.id
        callback_data = query.data
        
        if user_id not in self.user_sessions:
            self.user_sessions[user_id] = {
                'background': '',
                'current_program': None,
                'conversation_history': []
            }
        
        try:
            if callback_data == "compare":
                response = self.ai_assistant.analyze_programs(self.programs_data)
            elif callback_data == "electives":
                response = (
                    "📚 **Выборные дисциплины:**\n\n"
                    "Укажите, о какой программе вы хотите узнать:\n"
                    "• AI (Искусственный интеллект)\n"
                    "• AI Product\n\n"
                    "Или напишите: 'выборные дисциплины AI'"
                )
            elif callback_data == "requirements":
                response = self.ai_assistant.answer_question("требования", self.programs_data)
            elif callback_data == "cost":
                response = self.ai_assistant.answer_question("стоимость обучения", self.programs_data)
            elif callback_data == "career":
                response = self.ai_assistant.answer_question("карьерные перспективы", self.programs_data)
            elif callback_data == "background":
                response = (
                    "📝 **Расскажите о своем бэкграунде:**\n\n"
                    "Это поможет мне дать более точные рекомендации.\n\n"
                    "**Что можно указать:**\n"
                    "• Образование (бакалавриат, специальность)\n"
                    "• Опыт работы\n"
                    "• Навыки программирования\n"
                    "• Интересы в области ИИ/продуктов\n"
                    "• Карьерные цели\n\n"
                    "💡 Например: 'Бакалавр информатики, знаю Python, интересуюсь машинным обучением'"
                )
            elif callback_data == "help":
                response = (
                    "🤖 **Помощь по использованию бота:**\n\n"
                    "**Команды:**\n"
                    "/start - Начать работу с ботом\n"
                    "/menu - Главное меню\n"
                    "/help - Показать эту справку\n"
                    "/background - Рассказать о своем бэкграунде\n"
                    "/compare - Сравнить программы\n"
                    "/recommend - Получить рекомендацию\n"
                    "/electives - Выборные дисциплины\n"
                    "/requirements - Требования для поступления\n"
                    "/cost - Стоимость обучения\n"
                    "/career - Карьерные перспективы\n\n"
                    "**Примеры вопросов:**\n"
                    "• 'Расскажи о программе Искусственный интеллект'\n"
                    "• 'Какие выборные дисциплины есть в AI Product?'\n"
                    "• 'Какие требования для поступления?'\n"
                    "• 'Что лучше выбрать с моим бэкграундом?'\n\n"
                    "💡 Просто напишите свой вопрос, и я постараюсь помочь!"
                )
            elif callback_data == "menu":
                # Показываем главное меню
                user_name = query.from_user.first_name
                response = (
                    f"🎓 **Главное меню - {user_name}**\n\n"
                    "Выберите действие:"
                )
                # Создаем клавиатуру для меню
                keyboard = [
                    [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")],
                    [InlineKeyboardButton("📚 Выборные дисциплины", callback_data="electives")],
                    [InlineKeyboardButton("📋 Требования", callback_data="requirements")],
                    [InlineKeyboardButton("💰 Стоимость обучения", callback_data="cost")],
                    [InlineKeyboardButton("💼 Карьерные перспективы", callback_data="career")],
                    [InlineKeyboardButton("📝 Рассказать о себе", callback_data="background")],
                    [InlineKeyboardButton("❓ Помощь", callback_data="help")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await query.edit_message_text(response, reply_markup=reply_markup, parse_mode='Markdown')
                return  # Выходим, так как уже отправили ответ
            else:
                response = "Неизвестная команда. Попробуйте /help"
            
            await self.send_response(update, response, is_callback=True)
            
        except Exception as e:
            logger.error(f"Ошибка при обработке callback: {e}")
            await query.edit_message_text("😔 Произошла ошибка. Попробуйте еще раз.")
    
    async def send_response(self, update: Update, response: str, is_callback: bool = False, show_menu_button: bool = True):
        """Отправка ответа с разбивкой на части если нужно"""
        # Очищаем текст от проблемных Markdown символов
        cleaned_response = self.clean_markdown_text(response)
        
        # Кнопка "Назад в меню"
        keyboard = None
        if show_menu_button:
            keyboard = [[InlineKeyboardButton("🏠 Назад в меню", callback_data="menu")]]
            reply_markup = InlineKeyboardMarkup(keyboard)
        else:
            reply_markup = None
        
        if len(cleaned_response) <= MAX_MESSAGE_LENGTH:
            if is_callback:
                await update.callback_query.edit_message_text(
                    cleaned_response, 
                    parse_mode='Markdown',
                    reply_markup=reply_markup
                )
            else:
                await update.message.reply_text(
                    cleaned_response, 
                    parse_mode='Markdown',
                    reply_markup=reply_markup
                )
        else:
            # Разбиваем длинное сообщение на части
            parts = [cleaned_response[i:i+MAX_MESSAGE_LENGTH] for i in range(0, len(cleaned_response), MAX_MESSAGE_LENGTH)]
            
            for i, part in enumerate(parts):
                # Очищаем каждую часть отдельно
                cleaned_part = self.clean_markdown_text(part)
                # Показываем кнопку только в последней части
                part_reply_markup = reply_markup if i == len(parts) - 1 else None
                
                if i == 0:
                    if is_callback:
                        await update.callback_query.edit_message_text(
                            cleaned_part, 
                            parse_mode='Markdown',
                            reply_markup=part_reply_markup
                        )
                    else:
                        await update.message.reply_text(
                            cleaned_part, 
                            parse_mode='Markdown',
                            reply_markup=part_reply_markup
                        )
                else:
                    if is_callback:
                        await update.callback_query.message.reply_text(
                            cleaned_part, 
                            parse_mode='Markdown',
                            reply_markup=part_reply_markup
                        )
                    else:
                        await update.message.reply_text(
                            cleaned_part, 
                            parse_mode='Markdown',
                            reply_markup=part_reply_markup
                        )
    
    def run(self):
        """Запуск бота"""
        if not TELEGRAM_TOKEN:
            logger.error("TELEGRAM_TOKEN не установлен!")
            return
        
        # Создание приложения
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        
        # Добавление обработчиков
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("menu", self.menu_command))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("background", self.background_command))
        application.add_handler(CommandHandler("compare", self.compare_command))
        application.add_handler(CommandHandler("electives", self.electives_command))
        application.add_handler(CommandHandler("requirements", self.requirements_command))
        application.add_handler(CommandHandler("cost", self.cost_command))
        application.add_handler(CommandHandler("career", self.career_command))
        application.add_handler(CallbackQueryHandler(self.handle_callback))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Запуск бота
        logger.info("Бот запущен!")
        application.run_polling()

if __name__ == "__main__":
    bot = ITMOAdmissionsBot()
    bot.run()
