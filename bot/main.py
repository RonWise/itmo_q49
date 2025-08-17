#!/usr/bin/env python3
"""
Главный файл для запуска чат-бота ИТМО
"""

import argparse
import logging
import sys
import os

# Добавляем путь к src в sys.path
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from parser import ProgramParser
from telegram_bot import ITMOAdmissionsBot

def setup_logging():
    """Настройка логирования"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('bot.log'),
            logging.StreamHandler()
        ]
    )

def parse_data_only():
    """Только парсинг данных без запуска бота"""
    print("🔄 Запуск парсинга данных...")
    parser = ProgramParser()
    programs_data = parser.parse_all_programs()
    parser.save_programs_data(programs_data)
    print("✅ Парсинг завершен! Данные сохранены в data/programs_data.json")

def run_bot():
    """Запуск Telegram-бота"""
    print("🤖 Запуск Telegram-бота...")
    bot = ITMOAdmissionsBot()
    bot.run()

def main():
    """Главная функция"""
    parser = argparse.ArgumentParser(description='Чат-бот для помощи абитуриентам ИТМО')
    parser.add_argument('--parse-only', action='store_true', 
                       help='Только парсинг данных без запуска бота')
    parser.add_argument('--bot-only', action='store_true',
                       help='Только запуск бота без парсинга')
    
    args = parser.parse_args()
    
    setup_logging()
    
    if args.parse_only:
        parse_data_only()
    elif args.bot_only:
        run_bot()
    else:
        # По умолчанию: парсинг + запуск бота
        print("🚀 Запуск полного цикла: парсинг + бот")
        parse_data_only()
        print("\n" + "="*50 + "\n")
        run_bot()

if __name__ == "__main__":
    main()
