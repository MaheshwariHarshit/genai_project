# FILE: src/app/db/models.py
from sqlalchemy import Column, Integer, String, DateTime, Boolean, JSON, Float, Text
from sqlalchemy.sql import func
from app.db.base import Base

class User(Base):
    __tablename__ = 'users'
    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True)
    hashed_password = Column(String)
    role = Column(String, default='manager')
    full_name = Column(String, nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AuditLog(Base):
    __tablename__ = 'audit_logs'
    id = Column(Integer, primary_key=True, index=True)
    actor = Column(String)
    action = Column(String)
    payload = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

class AIOutputCache(Base):
    __tablename__ = 'ai_cache'
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String, unique=True, index=True)
    result = Column(JSON)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    ttl = Column(Integer, default=86400)
