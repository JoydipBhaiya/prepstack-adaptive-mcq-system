import os
import json

from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)


def generate_mcqs(

    section_text,

    num_questions=5,

    weak_questions=None,

    mastered_questions=None
):

    weak_questions = weak_questions or []

    mastered_questions = mastered_questions or []

    weak_focus_text = ""

    if len(weak_questions) > 0:

        weak_focus_text = (
            "\nFocus more on concepts related to:\n"
            + "\n".join(weak_questions[:5])
        )

    avoid_text = ""

    if len(mastered_questions) > 0:

        avoid_text = (
            "\nAvoid repeating questions too similar to:\n"
            + "\n".join(mastered_questions[:5])
        )

    prompt = f"""
Generate exactly {num_questions} multiple-choice questions from the study material below.

Return ONLY valid JSON.

Format:

[
  {{
    "question": "",
    "options": ["", "", "", ""],
    "correct_answer": "",
    "explanation": "",
    "topic": ""
  }}
]

Rules:
- Must return ONLY JSON
- No markdown
- No ```json
- Each question must have 4 options
- correct_answer must exactly match one option
- explanation must be short and clear

{weak_focus_text}

{avoid_text}

Study material:
{section_text[:4000]}
"""

    try:

        completion = client.chat.completions.create(

            model="llama-3.3-70b-versatile",

            messages=[
                {
                    "role": "user",
                    "content": prompt
                }
            ],

            temperature=0.3
        )

        text = completion.choices[0].message.content.strip()

        text = text.replace("```json", "")
        text = text.replace("```", "")
        text = text.strip()

        mcqs = json.loads(text)

        if not isinstance(mcqs, list):

            return []

        cleaned_mcqs = []

        for q in mcqs:

            if (
                "question" in q
                and "options" in q
                and "correct_answer" in q
            ):

                cleaned_mcqs.append({

                    "question": q.get(
                        "question",
                        ""
                    ),

                    "options": q.get(
                        "options",
                        []
                    ),

                    "correct_answer": q.get(
                        "correct_answer",
                        ""
                    ),

                    "explanation": q.get(
                        "explanation",
                        ""
                    ),

                    "topic": q.get(
                        "topic",
                        ""
                    )
                })

        return cleaned_mcqs

    except Exception as e:

        print("LLM ERROR:", str(e))

        return []