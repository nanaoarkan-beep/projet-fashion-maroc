import os

from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key-change-me")
    # Renseigner DATABASE_URL dans .env (voir .env.example)
    _db_url = os.getenv(
        "DATABASE_URL",
        "postgresql://postgres:xxxbassmalaxxx@localhost:5432/stock_vetement",
    )
    if _db_url.startswith("postgres://"):
        _db_url = _db_url.replace("postgres://", "postgresql://", 1)
    SQLALCHEMY_DATABASE_URI = _db_url
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        "connect_args": {"options": "-c search_path=cours_sql,public"}
    }
