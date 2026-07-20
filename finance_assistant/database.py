"""
Database connection and session management
"""
from sqlmodel import create_engine, Session, SQLModel
from finance_assistant.config import get_settings


engine = None


def get_engine():
    global engine
    if engine is None:
        settings = get_settings()
        engine = create_engine(
            settings.database_url,
            echo=False,
            connect_args={"check_same_thread": False} if "sqlite" in settings.database_url else {}
        )
    return engine


def init_db():
    """Initialize database tables"""
    SQLModel.metadata.create_all(get_engine())


def get_session():
    """Get database session"""
    with Session(get_engine()) as session:
        yield session