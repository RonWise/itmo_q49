import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, MessageHandler, CallbackQueryHandler, filters, ContextTypes
from typing import Dict, List
import json

from config import TELEGRAM_TOKEN, MAX_MESSAGE_LENGTH
from parser import ProgramParser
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
        self.parser = ProgramParser()
        self.ai_assistant = AIAssistant()
        self.programs_data = {}
        self.user_sessions = {}  # Хранение сессий пользователей
        
        # Загрузка данных программ
        self.load_programs_data()
    
    def load_programs_data(self):
        """Загрузка данных о программах"""
        try:
            self.programs_data = self.parser.load_programs_data()
            if not self.programs_data:
                logger.info("Данные программ не найдены. Запуск парсинга...")
                self.programs_data = self.parser.parse_all_programs()
                self.parser.save_programs_data(self.programs_data)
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
            "• Давать персональные рекомендации\n"
            "• Помогать с выбором дисциплин\n"
            "• Отвечать на вопросы о поступлении\n\n"
            "💡 Начни с рассказа о своем бэкграунде или задай вопрос!"
        )
        
        keyboard = [
            [InlineKeyboardButton("📊 Сравнить программы", callback_data="compare")],
            [InlineKeyboardButton("🎯 Получить рекомендацию", callback_data="recommend")],
            [InlineKeyboardButton("📚 Выборные дисциплины", callback_data="electives")],
            [InlineKeyboardButton("📋 Требования", callback_data="requirements")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(welcome_message, reply_markup=reply_markup)
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработчик команды /help"""
        help_text = (
            "🤖 **Помощь по использованию бота:**\n\n"
            "**Команды:**\n"
            "/start - Начать работу с ботом\n"
            "/help - Показать эту справку\n"
            "/background - Рассказать о своем бэкграунде\n"
            "/compare - Сравнить программы\n"
            "/recommend - Получить рекомендацию\n\n"
            "**Примеры вопросов:**\n"
            "• 'Расскажи о программе Искусственный интеллект'\n"
            "• 'Какие выборные дисциплины есть в AI Product?'\n"
            "• 'Какие требования для поступления?'\n"
            "• 'Что лучше выбрать с моим бэкграундом?'\n\n"
            "💡 Просто напишите свой вопрос, и я постараюсь помочь!"
        )
        
        await update.message.reply_text(help_text, parse_mode='Markdown')
    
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
        if not self.user_sessions[user_id]['background'] and len(message_text) > 20:
            self.user_sessions[user_id]['background'] = message_text
            response = (
                "✅ Спасибо! Ваш бэкграунд сохранен.\n\n"
                "Теперь я смогу давать более точные рекомендации.\n"
                "Задайте любой вопрос о программах!"
            )
            await update.message.reply_text(response)
            return
        
        # Получаем ответ от ИИ-ассистента
        try:
            user_background = self.user_sessions[user_id].get('background', '')
            response = self.ai_assistant.answer_question(message_text, self.programs_data, user_background)
            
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
            await self.send_response(update, response)
            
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
            elif callback_data == "recommend":
                user_background = self.user_sessions[user_id].get('background', '')
                response = self.ai_assistant.get_program_recommendation(user_background, self.programs_data)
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
            else:
                response = "Неизвестная команда. Попробуйте /help"
            
            await self.send_response(update, response, is_callback=True)
            
        except Exception as e:
            logger.error(f"Ошибка при обработке callback: {e}")
            await query.edit_message_text("😔 Произошла ошибка. Попробуйте еще раз.")
    
    async def send_response(self, update: Update, response: str, is_callback: bool = False):
        """Отправка ответа с разбивкой на части если нужно"""
        if len(response) <= MAX_MESSAGE_LENGTH:
            if is_callback:
                await update.callback_query.edit_message_text(response, parse_mode='Markdown')
            else:
                await update.message.reply_text(response, parse_mode='Markdown')
        else:
            # Разбиваем длинное сообщение на части
            parts = [response[i:i+MAX_MESSAGE_LENGTH] for i in range(0, len(response), MAX_MESSAGE_LENGTH)]
            
            for i, part in enumerate(parts):
                if i == 0:
                    if is_callback:
                        await update.callback_query.edit_message_text(part, parse_mode='Markdown')
                    else:
                        await update.message.reply_text(part, parse_mode='Markdown')
                else:
                    if is_callback:
                        await update.callback_query.message.reply_text(part, parse_mode='Markdown')
                    else:
                        await update.message.reply_text(part, parse_mode='Markdown')
    
    def run(self):
        """Запуск бота"""
        if not TELEGRAM_TOKEN:
            logger.error("TELEGRAM_TOKEN не установлен!")
            return
        
        # Создание приложения
        application = Application.builder().token(TELEGRAM_TOKEN).build()
        
        # Добавление обработчиков
        application.add_handler(CommandHandler("start", self.start))
        application.add_handler(CommandHandler("help", self.help_command))
        application.add_handler(CommandHandler("background", self.background_command))
        application.add_handler(CallbackQueryHandler(self.handle_callback))
        application.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, self.handle_message))
        
        # Запуск бота
        logger.info("Бот запущен!")
        application.run_polling()

if __name__ == "__main__":
    bot = ITMOAdmissionsBot()
    bot.run()
