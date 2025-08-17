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

def run_bot():
    """Запуск Telegram-бота"""
    print("🤖 Запуск Telegram-бота...")
    bot = ITMOAdmissionsBot()
    bot.run()

def main():
    """Главная функция"""
    parser = argparse.ArgumentParser(description='Чат-бот для помощи абитуриентам ИТМО')
    
    args = parser.parse_args()
    
    setup_logging()
    
    # Бот работает только с готовыми данными из JSON
    run_bot()

if __name__ == "__main__":
    main()
