# Project Context: REST API Refactoring & Testing (HW-13)

You are an expert Python Backend Engineer and QA Automation specialist. Your task is to refactor, secure, document, and test an existing FastAPI/Flask REST API application according to the requirements below.

## Tech Stack
- **Backend Framework:** FastAPI / Flask (Python 3.12)
- **Database ORM:** SQLAlchemy / Tortoise ORM
- **Caching:** Redis
- **Testing:** pytest, pytest-cov, pytest-asyncio
- **Documentation:** Sphinx (reStructuredText/Google docstring format)
- **Containerization:** Docker, Docker Compose

## Global Constraints & Security
1. **Zero Hardcoding:** All credentials, database URLs, Redis hosts, and secret keys MUST be read from environment variables via `pydantic-settings` or `os.getenv`.
2. **Environment Variables:** Update the `.env.example` file whenever a new variable (e.g., Redis config, Mail server config) is introduced. Never commit `.env`.
3. **Database Security:** Ensure any caching mechanism or password reset logic does not expose hashed passwords or sensitive data in plaintext.