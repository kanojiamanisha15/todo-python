from sqlalchemy.orm import relationship

from src.utils.db import Base
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey, DateTime, func


class TaskModel(Base):
    __tablename__ = 'tasks'
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String)
    description = Column(String)
    is_completed = Column(Boolean, default=False)

    user_id = Column(Integer, ForeignKey('user.id', ondelete='CASCADE'))

    files = relationship("TaskFileModel", back_populates="task", cascade='all, delete-orphan', lazy="selectin")

    user = relationship('UserModel', back_populates='tasks')

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

class TaskFileModel(Base):
    __tablename__ = 'task_files'

    id = Column(Integer, primary_key=True, index=True)
    task_id = Column(Integer, ForeignKey('tasks.id', ondelete='CASCADE'), nullable=False)

    original_name = Column(String, nullable=False)
    stored_name = Column(String, nullable=False)
    file_path = Column(String, nullable=False)
    file_size = Column(Integer, nullable=False)
    file_type = Column(String, nullable=False)

    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)

    task = relationship('TaskModel', back_populates='files')