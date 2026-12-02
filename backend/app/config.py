import os


def _get(name: str, default: str = "") -> str:
    return os.environ.get(name, default)


SECRET_KEY = _get("SECRET_KEY", "dev-only-change-me-please-32-bytes-long")
DATABASE_URL = _get("DATABASE_URL", "sqlite:///./academy.db")
ACCESS_MINUTES = int(_get("ACCESS_MINUTES", "30"))
REFRESH_DAYS = int(_get("REFRESH_DAYS", "30"))
ADMIN_EMAIL = _get("ADMIN_EMAIL", "")
ADMIN_PASSWORD = _get("ADMIN_PASSWORD", "")
CORS_ORIGINS = [o for o in _get("CORS_ORIGINS", "*").split(",") if o]
# AI proxy (any OpenAI-compatible endpoint, e.g. Groq / OpenRouter / Gemini-compat)
AI_BASE_URL = _get("AI_BASE_URL", "https://api.groq.com/openai/v1")
AI_API_KEY = _get("AI_API_KEY", "")
AI_MODEL = _get("AI_MODEL", "llama-3.3-70b-versatile")
# Optional SMTP for password reset mails
SMTP_HOST = _get("SMTP_HOST", "")
SMTP_PORT = int(_get("SMTP_PORT", "587"))
SMTP_USER = _get("SMTP_USER", "")
SMTP_PASS = _get("SMTP_PASS", "")
SMTP_FROM = _get("SMTP_FROM", "")
RATE_LIMIT_PER_MIN = int(_get("RATE_LIMIT_PER_MIN", "120"))
AUTH_RATE_LIMIT_PER_MIN = int(_get("AUTH_RATE_LIMIT_PER_MIN", "10"))
