from app.database.base import Base
from app.database.session import engine
import app.models  # noqa: F401 — registers all models with Base


def init_db() -> None:
    Base.metadata.create_all(bind=engine)
