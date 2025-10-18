# models.py
from sqlalchemy import Column, Integer, String, Text
from pgvector.sqlalchemy import Vector
from database import Base

class Note(Base):
    __tablename__ = "notes"

    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(String, unique=True, index=True)
    note = Column(Text, nullable=False)
    embedding = Column(Vector(384)) # 384 is the dimension of 'all-MiniLM-L6-v2'