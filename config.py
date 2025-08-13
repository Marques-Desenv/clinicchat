import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    CLINICORP_API_URL = os.getenv("CLINICORP_API_URL", "https://sistema.clinicorp.com/api")
    CLINICORP_API_KEY = os.getenv("CLINICORP_API_KEY")
    CLINICORP_CLINIC_ID = os.getenv("CLINICORP_CLINIC_ID")

    # OpenAI API (oficial)
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
    OPENAI_BASE_URL = os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")

    APP_NAME = "ClinicChat - Assistente Virtual Multiclínicas"
    APP_VERSION = "1.0.0"
    TIMEZONE = "America/Sao_Paulo"

    # Subdomínio público essencial (apenas webhook)
    WEBHOOK_PUBLIC_HOST = os.getenv("WEBHOOK_PUBLIC_HOST", "webhook.clinicchat.local")

    # URL do webhook para Z-API (padrão baseado no subdomínio público)
    WEBHOOK_URL = os.getenv("WEBHOOK_URL") or f"https://{WEBHOOK_PUBLIC_HOST}/webhook/zapi"

    # Z-API (para envio de mensagens)
    ZAPI_URL = os.getenv("ZAPI_URL", "https://api.z-api.io/v2")
    ZAPI_CLIENT_ID = os.getenv("ZAPI_CLIENT_ID")
    ZAPI_TOKEN = os.getenv("ZAPI_TOKEN")

    # Banco de dados (PostgreSQL)
    DB_HOST = os.getenv("DB_HOST", "localhost")
    DB_PORT = int(os.getenv("DB_PORT", "5432"))
    DB_USER = os.getenv("DB_USER", "clinicchat")
    DB_PASSWORD = os.getenv("DB_PASSWORD", "clinicchat")
    DB_NAME = os.getenv("DB_NAME", "clinicchat")
    DB_SSLMODE = os.getenv("DB_SSLMODE", "prefer")
    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        f"postgresql+psycopg://{DB_USER}:{DB_PASSWORD}@{DB_HOST}:{DB_PORT}/{DB_NAME}?sslmode={DB_SSLMODE}"
    )

    ESPECIALIDADES = [
        "Clínica Geral", "Ortodontia", "Endodontia", "Periodontia",
        "Implantodontia", "Odontopediatria", "Cirurgia Oral", "Prótese Dentária"
    ]

    HORARIOS_FUNCIONAMENTO = {
        "segunda": "08:00-18:00", "terca": "08:00-18:00", "quarta": "08:00-18:00",
        "quinta": "08:00-18:00", "sexta": "08:00-18:00", "sabado": "08:00-12:00",
        "domingo": "Fechado"
    }

    # Segurança e Autenticação
    SECRET_KEY = os.getenv("SECRET_KEY", "a_secret_key_that_is_long_and_random")
    ALGORITHM = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 24 * 7  # 7 dias
