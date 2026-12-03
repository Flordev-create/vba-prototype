from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Database connection URL
DATABASE_URL = "sqlite:///./vba.db"

# Create the databse engine
engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}
)

# Configure database sessions
SessionLocal = sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False
)

# Base class for database models
class Base(DeclarativeBase):
    pass 

# Database session dependancy
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()