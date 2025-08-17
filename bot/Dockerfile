FROM python:3.11-slim

# Установка системных зависимостей
RUN apt-get update && apt-get install -y \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Создание рабочей директории
WORKDIR /app

# Копирование файлов зависимостей
COPY requirements.txt .

# Установка зависимостей Python
RUN pip install --no-cache-dir -r requirements.txt

# Копирование исходного кода
COPY src/ ./src/
COPY main.py .
COPY demo.py .
COPY programs_data.json .

# Создание директории для логов
RUN mkdir -p logs

# Экспорт порта
EXPOSE 8080

# Запуск приложения
CMD ["python", "main.py"]
