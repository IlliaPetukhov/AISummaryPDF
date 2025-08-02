# 1. Вибір базового образу
FROM python:3.11-slim

# 2. Встановлення системних залежностей (для PyMuPDF)
RUN apt-get update && apt-get install -y \
    build-essential \
    poppler-utils \
    libglib2.0-0 \
    libsm6 \
    libxext6 \
    libxrender-dev \
    && rm -rf /var/lib/apt/lists/*

# 3. Створення робочого каталогу
WORKDIR /app

# 4. Копіюємо файли
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 5. Копіюємо решту коду
COPY . .

# 6. Порт, який відкриває контейнер
EXPOSE 8000

# 7. Команда запуску
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
