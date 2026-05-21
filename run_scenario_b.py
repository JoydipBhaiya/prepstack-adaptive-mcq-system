import random
import requests


BASE_URL = "http://127.0.0.1:8000"

SCENARIOS = [

    {
        "name": "scenario_b_iter1",
        "sections": "5,8"
    },

    {
        "name": "scenario_b_iter2",
        "sections": "6,8,9"
    },

    {
        "name": "scenario_b_iter3",
        "sections": "8"
    }
]


def simulate_answers(mcqs):

    results = []

    score = 0

    for q in mcqs:

        options = q["options"]

        correct_answer = q["correct_answer"]

        # simulate partially wrong answers
        user_answer = random.choice(options)

        is_correct = (
            user_answer == correct_answer
        )

        if is_correct:
            score += 1

        results.append({

            "section_id": q["section_id"],

            "question": q["question"],

            "options": q["options"],

            "correct_answer": correct_answer,

            "user_answer": user_answer,

            "explanation": q["explanation"],

            "topic": q["topic"],

            "is_correct": is_correct
        })

    return results, score


for scenario in SCENARIOS:

    print(
        f"\nRunning {scenario['name']}..."
    )

    # generate MCQs
    response = requests.post(

        f"{BASE_URL}/generate-mcqs",

        json={
            "sections": scenario["sections"],
            "num_questions": 5
        }
    )

    data = response.json()

    mcqs = data.get("mcqs", [])

    if not mcqs:

        print("Failed generating MCQs")
        continue

    # simulate answers
    question_results, score = simulate_answers(mcqs)

    # save session
    submit_payload = {

        "selected_sections": scenario["sections"],

        "score": score,

        "questions": question_results
    }

    save_response = requests.post(

        f"{BASE_URL}/submit-quiz",

        json=submit_payload
    )

    print(
        "Session saved:",
        save_response.json()
    )

    # export KB snapshot
    export_response = requests.post(

        f"{BASE_URL}/export-snapshot/{scenario['name']}"
    )

    print(
        "Export complete:",
        export_response.json()
    )

print("\nScenario B completed.")