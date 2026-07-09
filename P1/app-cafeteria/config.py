import os

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "super_secret_key")
    SQLALCHEMY_DATABASE_URI = os.getenv("DATABASE_URL", "sqlite:///cafeteria.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False
