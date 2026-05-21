from fastapi import APIRouter, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session as DBSession

from app.services.pdf_parser import extract_sections
from app.services.llm_service import generate_mcqs
from app.services.export_service import export_iteration_output

from app.db.session import get_db

from app.models.models import (
    Session,
    Question
)

from app.models.schemas import (
    QuizResult
)

router = APIRouter()

PDF_PATH = "data/SLATEFALL_DOSSIER.pdf"

QUESTIONS_PER_SECTION = 5


class SectionRequest(BaseModel):

    sections: str
    num_questions: int = 5


@router.post("/generate-mcqs")
def generate_questions(
    request: SectionRequest
):

    sections = extract_sections(PDF_PATH)

    try:

        section_numbers = [

            int(s.strip())

            for s in request.sections.split(",")
        ]

    except ValueError:

        return {
            "error": "Sections must be numbers separated by commas"
        }

    invalid_sections = []

    for num in section_numbers:

        if num < 1 or num > len(sections):

            invalid_sections.append(num)

    if invalid_sections:

        return {
            "error": f"Invalid sections: {invalid_sections}"
        }

    all_mcqs = []

    for num in section_numbers:

        section_content = sections[
            num - 1
        ]["content"]

        raw_mcqs = generate_mcqs(

            section_content[:4000],

            request.num_questions
        )

        if not isinstance(raw_mcqs, list):

            return {
                "error": f"Failed generating MCQs for section {num}"
            }

        for q in raw_mcqs:

            fixed_question = {

                "question": str(
                    q.get("question", "")
                ),

                "options": list(
                    q.get("options", [])
                ),

                "correct_answer": str(
                    q.get("correct_answer", "")
                ),

                "explanation": str(
                    q.get("explanation", "")
                ),

                "topic": f"Section {num}",

                "section_id": int(num)
            }

            all_mcqs.append(fixed_question)

    return {

        "selected_sections": section_numbers,

        "questions_per_section": request.num_questions,

        "total_questions": len(all_mcqs),

        "mcqs": all_mcqs
    }


@router.get("/adaptive-mcqs")
def adaptive_mcqs(
    num_questions: int = 5,
    db: DBSession = Depends(get_db)
):

    all_questions = db.query(Question).all()

    if not all_questions:

        return {
            "message": "No quiz history found."
        }

    section_stats = {}

    for q in all_questions:

        sid = q.section_id

        if sid is None:
            continue

        if sid not in section_stats:

            section_stats[sid] = {
                "correct": 0,
                "wrong": 0
            }

        if q.is_correct:

            section_stats[sid]["correct"] += 1

        else:

            section_stats[sid]["wrong"] += 1

    print("\n===== SECTION STATS =====")

    for sid, stats in section_stats.items():

        total = stats["correct"] + stats["wrong"]

        percentage = 0

        if total > 0:

            percentage = (
                stats["wrong"] / total
            ) * 100

        print(
            f"Section {sid} -> "
            f"Correct: {stats['correct']} | "
            f"Wrong: {stats['wrong']} | "
            f"Weakness: {percentage:.2f}%"
        )

    print("=========================\n")

    weakest_section = None

    highest_weakness_score = -1

    for sid, stats in section_stats.items():

        total_attempts = (
            stats["correct"] + stats["wrong"]
        )

        if total_attempts == 0:
            continue

        weakness_score = (
            stats["wrong"] / total_attempts
        )

        if weakness_score > highest_weakness_score:

            highest_weakness_score = weakness_score

            weakest_section = sid

    if weakest_section is None:

        return {
            "message": "No weak section detected."
        }

    sections = extract_sections(PDF_PATH)

    if weakest_section < 1 or weakest_section > len(sections):

        return {
            "error": "Invalid adaptive section detected"
        }

    selected_content = sections[
        weakest_section - 1
    ]["content"]

    wrong_questions = db.query(Question).filter(
        Question.section_id == weakest_section,
        Question.is_correct == False
    ).all()

    correct_questions = db.query(Question).filter(
        Question.section_id == weakest_section,
        Question.is_correct == True
    ).all()

    weak_question_texts = [
        q.question
        for q in wrong_questions
    ]

    mastered_question_texts = [
        q.question
        for q in correct_questions
    ]

    mcqs = generate_mcqs(
        selected_content[:4000],
        num_questions,
        weak_questions=weak_question_texts,
        mastered_questions=mastered_question_texts
    )

    if not isinstance(mcqs, list):

        return {
            "error": "Failed to generate adaptive MCQs"
        }

    cleaned_mcqs = []

    for q in mcqs:

        cleaned_mcqs.append({

            "question": str(
                q.get("question", "")
            ),

            "options": list(
                q.get("options", [])
            ),

            "correct_answer": str(
                q.get("correct_answer", "")
            ),

            "explanation": str(
                q.get("explanation", "")
            ),

            "topic": f"Section {weakest_section}",

            "section_id": int(weakest_section)
        })

    return {

        "adaptive_topic": f"Section {weakest_section}",

        "section_id": weakest_section,

        "weakness_score": round(
            highest_weakness_score,
            2
        ),

        "mcqs": cleaned_mcqs
    }


@router.post("/submit-quiz")
def submit_quiz_result(

    result: QuizResult,

    db: DBSession = Depends(get_db)
):

    new_session = Session(

        selected_sections=result.selected_sections,

        score=result.score
    )

    db.add(new_session)

    db.commit()

    db.refresh(new_session)

    for q in result.questions:

        question_record = Question(

            session_id=new_session.id,

            section_id=q.section_id,

            question=q.question,

            options=", ".join(q.options),

            correct_answer=q.correct_answer,

            user_answer=q.user_answer,

            explanation=q.explanation,

            topic=q.topic,

            is_correct=q.is_correct
        )

        db.add(question_record)

    db.commit()


    import os
    import json

    iteration_name = f"scenario_b_iter{new_session.id}"

    output_folder = os.path.join(
        "outputs",
        iteration_name
    )

    os.makedirs(
        output_folder,
        exist_ok=True
    )

    questions_data = []

    for q in result.questions:

        questions_data.append({

            "section_id": q.section_id,

            "question": q.question,

            "options": q.options,

            "correct_answer": q.correct_answer,

            "user_answer": q.user_answer,

            "is_correct": q.is_correct,

            "topic": q.topic
        })

    kb_snapshot = {

        "session_id": new_session.id,

        "selected_sections": result.selected_sections,

        "score": result.score,

        "total_questions": len(result.questions),

        "questions": questions_data
    }

    questions_file = os.path.join(

        output_folder,

        f"questions_iter{new_session.id}.json"
    )

    kb_file = os.path.join(

        output_folder,

        f"kb_snapshot_iter{new_session.id}.json"
    )

    with open(
        questions_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            questions_data,
            f,
            indent=4
        )

    with open(
        kb_file,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            kb_snapshot,
            f,
            indent=4
        )

    return {

        "message": "Quiz session saved",

        "session_id": new_session.id,

        "export_folder": output_folder
    }


@router.get("/kb-snapshot")
def kb_snapshot(

    db: DBSession = Depends(get_db)
):

    sessions = db.query(Session).order_by(
        Session.id.desc()
    ).limit(5).all()

    snapshot = []

    for s in sessions:

        questions = db.query(Question).filter(
            Question.session_id == s.id
        ).all()

        snapshot.append({

            "session_id": s.id,

            "selected_sections": s.selected_sections,

            "score": s.score,

            "questions": [

                {
                    "question": q.question,

                    "user_answer": q.user_answer,

                    "correct_answer": q.correct_answer,

                    "is_correct": q.is_correct,

                    "section_id": q.section_id
                }

                for q in questions
            ]
        })

    return {
        "snapshot": snapshot
    }


@router.get("/export-snapshot/{iteration_name}")
def export_snapshot(
    iteration_name: str,
    db: DBSession = Depends(get_db)
):

    sessions = db.query(Session).order_by(
        Session.id.desc()
    ).limit(5).all()

    snapshot = []

    for s in sessions:

        questions = db.query(Question).filter(
            Question.session_id == s.id
        ).all()

        snapshot.append({

            "session_id": s.id,

            "selected_sections": s.selected_sections,

            "score": s.score,

            "questions": [

                {
                    "question": q.question,

                    "user_answer": q.user_answer,

                    "correct_answer": q.correct_answer,

                    "is_correct": q.is_correct,

                    "section_id": q.section_id
                }

                for q in questions
            ]
        })

    export_result = export_iteration_output(

        iteration_name=iteration_name,

        questions=snapshot,

        kb_snapshot=snapshot
    )

    return {

        "message": "Snapshot exported",

        "files": export_result
    }