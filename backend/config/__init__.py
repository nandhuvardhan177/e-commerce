from flask_sqlalchemy import SQLAlchemy
from .db import Config

db = SQLAlchemy()

__all__ = ['db', 'Config']
