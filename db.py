from sqlalchemy import Column, DateTime, Integer, String, create_engine, func
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker

Base = declarative_base()


class Reminder(Base):
    __tablename__ = "reminders"

    id = Column(Integer, primary_key=True)
    trigger = Column(String, nullable=False)
    action = Column(String, nullable=False)
    category = Column(String, nullable=True)
    tags = Column(String, nullable=True)
    status = Column(String, default="active")
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    last_triggered = Column(DateTime(timezone=True), nullable=True)  # 👈 new


engine = create_engine("sqlite:///reminders.db")
Base.metadata.create_all(engine)

Session = sessionmaker(bind=engine)
