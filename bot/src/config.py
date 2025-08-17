import os
from dotenv import load_dotenv

load_dotenv()

# URLs магистерских программ
PROGRAM_URLS = {
    'ai': 'https://abit.itmo.ru/program/master/ai',
    'ai_product': 'https://abit.itmo.ru/program/master/ai_product'
}

# Telegram Bot Token
TELEGRAM_TOKEN = os.getenv('TELEGRAM_TOKEN')

# OpenAI API Key
OPENAI_API_KEY = os.getenv('OPENAI_API_KEY')

# Настройки парсинга
PARSING_DELAY = 1  # секунды между запросами
REQUEST_TIMEOUT = 30  # таймаут запросов

# Настройки бота
MAX_MESSAGE_LENGTH = 4096
MAX_HISTORY_LENGTH = 50
