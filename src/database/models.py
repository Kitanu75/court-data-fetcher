from sqlalchemy import Column, Integer, String, Text, DateTime
from sqlalchemy.ext.declarative import declarative_base
from datetime import datetime

Base = declarative_base()

class SearchHistory(Base):
    __tablename__ = 'search_history'
    id = Column(Integer, primary_key=True)
    case_type = Column(String(100))
    case_number = Column(String(50))
    case_year = Column(String(10))
    timestamp = Column(DateTime, default=datetime.utcnow)
    raw_response = Column(Text)
    user_ip = Column(String(45))  # Optional: store user IP for tracking
