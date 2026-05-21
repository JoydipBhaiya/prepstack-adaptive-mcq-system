from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    ForeignKey,
    DateTime
)

from sqlalchemy.orm import relationship

from sqlalchemy.sql import func

from app.db.database import Base


class Session(Base):

    __tablename__ = "sessions"

    id = Column(Integer, primary_key=True, index=True)

    selected_sections = Column(String)

    score = Column(Integer)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    questions = relationship(
        "Question",
        back_populates="session"
    )


class Question(Base):

    __tablename__ = "questions"

    id = Column(Integer, primary_key=True, index=True)

    session_id = Column(
        Integer,
        ForeignKey("sessions.id")
    )

    section_id = Column(Integer)

    question = Column(String)

    options = Column(String)

    correct_answer = Column(String)

    user_answer = Column(String)

    explanation = Column(String)

    topic = Column(String)

    is_correct = Column(Boolean)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )

    session = relationship(
        "Session",
        back_populates="questions"
    )


class QuizAttempt(Base):

    __tablename__ = "quiz_attempts"

    id = Column(Integer, primary_key=True, index=True)

    section = Column(String)

    topic = Column(String)

    question = Column(String)

    user_answer = Column(String)

    correct_answer = Column(String)

    is_correct = Column(Boolean)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now()
    )