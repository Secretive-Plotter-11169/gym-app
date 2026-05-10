from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from config import get_settings

settings = get_settings()

# Create database engine
# postgresql://user:password@host:port/database
engine = create_engine(
    settings.database_url,
    echo=settings.api_debug,  # Print SQL queries if debug is True
    pool_pre_ping=True,  # Verify connection before using it
)

# Create a session factory
SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

# Base class for all models
Base = declarative_base()

def get_db():
    """
    Dependency for FastAPI routes.
    Provides a database session to each request.
    Automatically closes the session after request is done.
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """
    Creates all tables in the database.
    Run this once when setting up the project.
    """
    Base.metadata.create_all(bind=engine)
