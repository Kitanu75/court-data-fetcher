from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from .models import Base
import os

# Use SQLite for simplicity; you can switch to PostgreSQL if needed
DB_PATH = os.getenv('CASE_FETCHER_DB', 'sqlite:///court_data_fetcher.db')
engine = create_engine(DB_PATH, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Create tables if they don't exist
Base.metadata.create_all(bind=engine)
