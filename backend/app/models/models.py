from datetime import datetime
from typing import Optional
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON
from sqlalchemy.orm import DeclarativeBase, relationship


class Base(DeclarativeBase):
    pass


class ResearchTask(Base):
    __tablename__ = "research_task"

    id = Column(Integer, primary_key=True, autoincrement=True)
    topic = Column(String(500), nullable=False)
    status = Column(String(50), default="pending")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    chapters = relationship("ReportSection", back_populates="task", cascade="all, delete-orphan")
    sources = relationship("SourcePage", back_populates="task", cascade="all, delete-orphan")
    chat_histories = relationship("ChatHistory", back_populates="task", cascade="all, delete-orphan")


class ReportSection(Base):
    __tablename__ = "report_section"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("research_task.id"), nullable=False)
    title = Column(String(200), nullable=False)
    content = Column(Text, default="")
    order_index = Column(Integer, default=0)
    status = Column(String(50), default="pending")
    sources = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    task = relationship("ResearchTask", back_populates="chapters")


class SourcePage(Base):
    __tablename__ = "source_page"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("research_task.id"), nullable=False)
    url = Column(String(1000), nullable=False)
    title = Column(String(500))
    content = Column(Text)
    vector_ids = Column(JSON, default=list)
    created_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("ResearchTask", back_populates="sources")
    chunks = relationship("Chunk", back_populates="source", cascade="all, delete-orphan")


class Chunk(Base):
    __tablename__ = "chunk"

    id = Column(Integer, primary_key=True, autoincrement=True)
    source_id = Column(Integer, ForeignKey("source_page.id"), nullable=False)
    content = Column(Text, nullable=False)
    vector_id = Column(Integer, nullable=True)
    chunk_metadata = Column(JSON, default=dict)
    created_at = Column(DateTime, default=datetime.utcnow)

    source = relationship("SourcePage", back_populates="chunks")


class ChatHistory(Base):
    __tablename__ = "chat_history"

    id = Column(Integer, primary_key=True, autoincrement=True)
    task_id = Column(Integer, ForeignKey("research_task.id"), nullable=False)
    role = Column(String(20), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    task = relationship("ResearchTask", back_populates="chat_histories")
