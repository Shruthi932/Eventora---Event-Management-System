from sqlalchemy import Column, Integer, String, Float, DateTime
from app.database import Base


class Event(Base):
    __tablename__ = "events"

    id = Column(Integer, primary_key=True, index=True)
    event_code = Column(String(50), unique=True, nullable=False)
    name = Column(String(150), nullable=False)
    venue = Column(String(200), nullable=False)
    category = Column(String(100), nullable=False)
    date_time = Column(DateTime, nullable=False)
    ticket_price = Column(Float, nullable=False)
    seats_available = Column(Integer, nullable=False)