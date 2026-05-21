from pydantic import BaseModel

from typing import List


class QuizSubmission(BaseModel):

    topic: str

    question: str

    is_correct: bool


class QuestionResult(BaseModel):

    section_id: int

    question: str

    options: List[str]

    correct_answer: str

    user_answer: str

    explanation: str

    topic: str

    is_correct: bool


class QuizResult(BaseModel):

    selected_sections: str

    score: int

    questions: List[QuestionResult]