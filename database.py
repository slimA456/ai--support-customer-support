import os
from pathlib import Path

from dotenv import load_dotenv
from sqlalchemy import create_engine, URL, text
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Load configuration
env_path = Path(__file__).resolve().parent / ".env"
load_dotenv(env_path)

# Configure database connection
DATABASE_URL = URL.create(
    drivername="postgresql+psycopg2",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", "5432")),
    database=os.getenv("DB_NAME")
)

# Create database engine
engine = create_engine(DATABASE_URL)

# Create session factory
SessionLocal = sessionmaker(bind=engine)


# Base class for database models
class Base(DeclarativeBase):
    pass


# Database connection for API endpoints
def get_db():
    db = SessionLocal()

    try:
        yield db
    finally:
        db.close()


# Test database connection
if __name__ == "__main__":

    with engine.connect() as connection:

        result = connection.execute(
            text("SELECT current_database()")
        )

        print("Database connected successfully")
        print("Connected to:", result.scalar())