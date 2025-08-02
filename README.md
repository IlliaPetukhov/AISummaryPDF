```markdown
# 📄 PDF Summary AI

PDF Summary AI is a simple web API that allows users to upload PDF documents (up to 50MB, 100 pages) and get an AI-generated summary using the OpenAI API via OpenRouter. This app is built with Django REST Framework.

---

## ✨ Features

- Upload PDF files up to 50MB  
- Extracts text from PDFs including pages with images and tables  
- Summarizes each page in detail using OpenAI (GPT-3.5-turbo)  
- Creates one full summary for the entire document  
- Rate limiting (1 POST request per minute per user)  
- Stores last 5 generated summaries per session  
- Supports multi-threaded processing for speed  

---

## 📦 Tech Stack

- Python 3.11  
- Django 5.x  
- Django REST Framework  
- OpenAI (via OpenRouter)  
- PyMuPDF (fitz)  
- Docker & Docker Compose  

---

## ⚙️ How to Run the Project

### 1. Clone the repository

```bash
git clone https://github.com/IlliaPetukhov/AISummaryPDF.git
cd AISummaryPDF
```

### 2. Create `.env` file

Create a file named `.env` in the root folder:

```env
DJANGO_SECRET_KEY=your_secret_key_here
OPENROUTER_API_KEY=your_openrouter_key_here
DEBUG=True
```

### 3. Build and start with Docker

```bash
docker-compose up --build
```

The app will run at:  
**http://localhost:8000**

---

## 🌐 API Endpoints

### `POST /pdf/`  
Upload a PDF file and generate a summary.

- Method: `POST`
- Form field: `file` (PDF, max 50MB)

**Response example:**

```json
{
  "file": "http://localhost:8000/pdf_media/pdf_summary/example.pdf",
  "ai_summary": "This document explains...",
  "created_at": "2025-08-01T12:34:56Z",
  "session_id": "abc123"
}
```

---

### `GET /pdf/`  
Returns the last 5 processed PDF summaries for the current session.

---

## 🧪 PDF Processing

The app uses PyMuPDF (`fitz`) to read text from each PDF page.  
Then it:

1. Sends small chunks (3 pages) to OpenAI to generate summaries  
2. Merges all those summaries  
3. Sends the merged summary back to OpenAI to generate one final summary of the document

---

## 🧠 Throttling (Rate Limit)

To prevent abuse, throttling is enabled:

- Only **1 PDF upload (POST)** per minute per user (per session)
- Based on Django sessions

Defined in `settings.py`:

```python
REST_FRAMEWORK = {
  'DEFAULT_THROTTLE_CLASSES': [
    'rest_framework.throttling.ScopedRateThrottle',
  ],
  'DEFAULT_THROTTLE_RATES': {
    'pdf_post': '1/minute',
  }
}
```

---

## 📁 .env Required Variables

You must set the following variables in your `.env` file:

```env
DJANGO_SECRET_KEY=your_secret_key
OPENROUTER_API_KEY=your_openrouter_api_key
DEBUG=True
```

---

## 🐳 Docker Setup

### Dockerfile

```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

EXPOSE 8000

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

---

### docker-compose.yml

```yaml
version: '3.8'

services:
  web:
    build: .
    ports:
      - "8000:8000"
    volumes:
      - .:/app
    environment:
      - DJANGO_SECRET_KEY=${DJANGO_SECRET_KEY}
      - OPENROUTER_API_KEY=${OPENROUTER_API_KEY}
      - DEBUG=${DEBUG}
```

---

## 🗂 Folder Structure

```
AISummaryPDF/
├── pdf/                    # App folder
│   ├── models.py
│   ├── views.py
│   ├── serializers.py
│   └── services.py
├── pdf_media/              # Uploaded PDF files
├── pdf_summary_api/        # Django config
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
├── .env
└── README.md
```

## 👨‍💻 Author

**Illia Petukhov**  
[GitHub Profile](https://github.com/IlliaPetukhov)
```
