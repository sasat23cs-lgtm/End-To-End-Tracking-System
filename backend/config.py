"""
Application configuration.
Values are read from environment variables where possible so the same
codebase can move from dev -> staging -> production without code changes.
"""
import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))


class Config:
    # --- Core ---
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL", f"sqlite:///{os.path.join(BASE_DIR, 'instance', 'tracker.db')}"
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # --- JWT ---
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "dev-jwt-secret-change-in-production")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(days=7)
    JWT_TOKEN_LOCATION = ["headers", "cookies"]
    JWT_COOKIE_CSRF_PROTECT = True
    JWT_COOKIE_SECURE = False  # set True behind HTTPS in production

    # --- CSRF (Flask-WTF, used for server-rendered forms) ---
    WTF_CSRF_ENABLED = True

    # --- Uploads ---
    UPLOAD_FOLDER = os.path.join(BASE_DIR, "backend", "static", "uploads")
    MAX_CONTENT_LENGTH = 8 * 1024 * 1024  # 8 MB

    # --- Alerting thresholds (sensor monitoring) ---
    TEMP_MIN_C = 2
    TEMP_MAX_C = 30
    HUMIDITY_MAX_PERCENT = 65
    GAS_LEAK_THRESHOLD_PPM = 50
    PRESSURE_MIN_KPA = 95
    PRESSURE_MAX_KPA = 105

    # --- Notifications (stubbed; wire real providers via env vars) ---
    SMTP_HOST = os.environ.get("SMTP_HOST", "")
    SMTP_PORT = int(os.environ.get("SMTP_PORT", "587"))
    SMTP_USER = os.environ.get("SMTP_USER", "")
    SMTP_PASSWORD = os.environ.get("SMTP_PASSWORD", "")
    SMS_API_KEY = os.environ.get("SMS_API_KEY", "")


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    DEBUG = False
    JWT_COOKIE_SECURE = True


config_by_name = {
    "development": DevelopmentConfig,
    "production": ProductionConfig,
}
