import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave-secreta-ferreteria'
    SQLALCHEMY_DATABASE_URI = 'sqlite:///ferreteria.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False