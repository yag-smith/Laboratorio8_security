import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()

# Ruta absoluta al directorio raíz del proyecto
BASEDIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    # Flask
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-CHANGE-IN-PRODUCTION')

    # SQLite con ruta absoluta -> techstore.db queda en la raíz del proyecto
    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        f'sqlite:///{os.path.join(BASEDIR, "techstore.db")}'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # JWT
    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-CHANGE-IN-PRODUCTION')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=1)
    JWT_PRE_MFA_TOKEN_EXPIRES = timedelta(minutes=5)

    # Políticas de seguridad
    MAX_LOGIN_ATTEMPTS = 5
    MAX_MFA_ATTEMPTS = 3
    LOCK_DURATION_MINUTES = 15

    # MFA
    MFA_ISSUER = 'TechStore'