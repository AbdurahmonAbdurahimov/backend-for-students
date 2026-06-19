from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import Column, Integer, DateTime
from datetime import datetime, timezone


class Base(DeclarativeBase):
    pass


def utcnow():
    return datetime.now(timezone.utc)
