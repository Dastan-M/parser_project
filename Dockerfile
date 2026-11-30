# Базовый образ
FROM python:3.12-slim

# Рабочая папка
WORKDIR /app

# Сначала копируем requirements.txt — так Docker закэширует установку библиотек
COPY requirements.txt .

# Устанавливаем ТОЛЬКО Python-библиотеки (без системных зависимостей Chromium)
RUN pip install --no-cache-dir -r requirements.txt

# Копируем остальной код
COPY . .

# Делаем entrypoint.sh исполняемым
RUN sed -i 's/\r$//' entrypoint.sh && chmod +x entrypoint.sh

# Переменные окружения
ENV DATA_DIR=/data

# По умолчанию запускаем парсер (API переопределит это через docker-compose)
ENTRYPOINT ["./entrypoint.sh"]