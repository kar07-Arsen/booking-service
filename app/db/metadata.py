# Импортируем все модели, чтобы они зарегистрировались в Base.metadata
from app.db.base import Base
from app import models  # noqa: F401

target_metadata = Base.metadata