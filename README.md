# UMT-pythonweb-hw-11

REST API для зберігання та управління контактами з аутентифікацією, JWT-авторизацією, верифікацією email та Cloudinary.

## Стек технологій

- **FastAPI** + **Uvicorn**
- **SQLAlchemy 2.0** (ORM) + **PostgreSQL**
- **Pydantic v2** (валідація)
- **python-jose** (JWT) + **passlib** (bcrypt)
- **slowapi** (rate limiting)
- **Cloudinary** (аватари)
- **aiosmtplib** (email-верифікація)
- **Docker Compose** (PostgreSQL + Mailpit + API)

## Швидкий старт

### 1. Клонувати та налаштувати

```bash
git clone https://github.com/<your-username>/UMT-pythonweb-hw-11.git
cd UMT-pythonweb-hw-11
cp .env.example .env
# Відредагувати .env — вказати JWT_SECRET, Cloudinary ключі тощо
```

### 2. Запустити через Docker Compose

```bash
docker compose up --build
```

Сервіси:
- **API**: http://localhost:8000
- **Swagger UI**: http://localhost:8000/docs
- **Mailpit UI** (перегляд листів): http://localhost:8025

### 3. Або запустити локально (без Docker)

```bash
python -m venv venv
venv\Scripts\activate        # Windows
pip install -r requirements.txt
uvicorn app.main:app --reload
```

> Переконайтесь, що PostgreSQL працює і `DATABASE_URL` у `.env` вказує на нього.

## API ендпоінти

| Метод  | Шлях                          | Auth      | Статус |
|--------|-------------------------------|-----------|--------|
| POST   | `/auth/register`              | —         | 201    |
| POST   | `/auth/login`                 | —         | 200    |
| GET    | `/auth/verify-email?token=..` | —         | 200    |
| GET    | `/me`                         | JWT + RL  | 200    |
| PATCH  | `/me/avatar`                  | JWT       | 200    |
| POST   | `/contacts`                   | JWT       | 201    |
| GET    | `/contacts`                   | JWT       | 200    |
| GET    | `/contacts/upcoming-birthdays`| JWT       | 200    |
| GET    | `/contacts/{id}`              | JWT       | 200    |
| PUT    | `/contacts/{id}`              | JWT       | 200    |
| DELETE | `/contacts/{id}`              | JWT       | 204    |

## Приклад використання

### Реєстрація

```bash
curl -X POST http://localhost:8000/auth/register \
  -H "Content-Type: application/json" \
  -d '{"username":"alice","email":"alice@test.com","password":"secret123"}'
```

### Логін

```bash
curl -X POST http://localhost:8000/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"alice@test.com","password":"secret123"}'
# Відповідь: {"access_token":"eyJ...","token_type":"bearer"}
```

### Запит із токеном

```bash
curl http://localhost:8000/contacts \
  -H "Authorization: Bearer eyJ..."
```

## Верифікація email

Після реєстрації на вказану пошту відправляється лист з посиланням для підтвердження. У dev-режимі (Docker Compose) листи можна переглянути у **Mailpit UI**: http://localhost:8025

## Змінні середовища

Див. [.env.example](.env.example) для повного списку.
