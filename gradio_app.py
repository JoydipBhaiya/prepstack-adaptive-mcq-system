import gradio as gr
import requests

API_URL = "http://127.0.0.1:8000/generate-mcqs"

SUBMIT_API = "http://127.0.0.1:8000/submit-quiz"

ADAPTIVE_API = "http://127.0.0.1:8000/adaptive-mcqs"

quiz_data = []

current_sections = ""

current_num_questions = 5

MAX_VISIBLE_QUESTIONS = 50


def hide_all_questions():

    return [

        gr.update(
            visible=False,
            value=None
        )

        for _ in range(MAX_VISIBLE_QUESTIONS)
    ]


def populate_questions(

    section_input,

    num_questions
):

    global quiz_data
    global current_sections
    global current_num_questions

    quiz_data = []

    if not section_input.strip():

        return [

            "Please enter section numbers."

        ] + hide_all_questions()

    current_sections = section_input.strip()

    current_num_questions = int(num_questions)

    payload = {

        "sections": current_sections,

        "num_questions": current_num_questions
    }

    try:

        response = requests.post(

            API_URL,

            json=payload
        )

        data = response.json()

    except Exception as e:

        return [

            f"Backend Error: {str(e)}"

        ] + hide_all_questions()

    if "error" in data:

        return [

            data["error"]

        ] + hide_all_questions()

    quiz_data = data.get(
        "mcqs",
        []
    )

    if len(quiz_data) == 0:

        return [

            "No MCQs generated"

        ] + hide_all_questions()

    updates = []

    for i, q in enumerate(quiz_data):

        updates.append(

            gr.update(

                choices=q["options"],

                label=(
                    f"Q{i+1} | "
                    f"Section {q.get('section_id', '?')} | "
                    f"{q['question']}"
                ),

                visible=True,

                value=None
            )
        )

    while len(updates) < MAX_VISIBLE_QUESTIONS:

        updates.append(

            gr.update(
                visible=False,
                value=None
            )
        )

    return [

        (
            f"Quiz Loaded Successfully | "
            f"Sections: {current_sections} | "
            f"{current_num_questions} Questions Per Section | "
            f"Total Questions: {len(quiz_data)}"
        )

    ] + updates


def load_adaptive_quiz():

    global quiz_data
    global current_sections
    global current_num_questions

    quiz_data = []

    try:

        response = requests.get(

            ADAPTIVE_API,

            params={
                "num_questions": current_num_questions
            }
        )

        data = response.json()

    except Exception as e:

        return [

            f"Backend Error: {str(e)}"

        ] + hide_all_questions()

    if "mcqs" not in data:

        return [

            data.get(
                "message",
                "No adaptive quiz available"
            )

        ] + hide_all_questions()

    quiz_data = data["mcqs"]

    adaptive_section = data.get(
        "section_id",
        0
    )

    current_sections = str(
        adaptive_section
    )

    updates = []

    for i, q in enumerate(quiz_data):

        updates.append(

            gr.update(

                choices=q["options"],

                label=(

                    f"Adaptive Q{i+1} | "

                    f"Section {adaptive_section} | "

                    f"{q['question']}"
                ),

                visible=True,

                value=None
            )
        )

    while len(updates) < MAX_VISIBLE_QUESTIONS:

        updates.append(

            gr.update(
                visible=False,
                value=None
            )
        )

    return [

        (
            f"Adaptive Quiz Loaded | "
            f"Weak Section: {adaptive_section} | "
            f"{len(quiz_data)} Questions Generated"
        )

    ] + updates


def submit_quiz(*answers):

    global quiz_data
    global current_sections

    if len(quiz_data) == 0:

        return "No quiz loaded."

    result_text = ""

    score = 0

    wrong_count = 0

    question_results = []

    answered_questions = 0

    for i, user_answer in enumerate(answers):

        if i >= len(quiz_data):

            continue

        q = quiz_data[i]

        # Skip unanswered questions
        if user_answer is None:

            continue

        answered_questions += 1

        correct = q["correct_answer"]

        is_correct = (
            user_answer == correct
        )

        if is_correct:

            score += 1

        else:

            wrong_count += 1

        result_text += (

            f"\nQ{i+1}: "

            f"{q['question']}\n"
        )

        result_text += (

            f"Section: "

            f"{q.get('section_id', 0)}\n"
        )

        result_text += (

            f"Your Answer: "

            f"{user_answer}\n"
        )

        result_text += (

            f"Correct Answer: "

            f"{correct}\n"
        )

        if is_correct:

            result_text += (
                "Result: Correct\n"
            )

        else:

            result_text += (
                "Result: Wrong\n"
            )

            result_text += (

                f"Explanation: "

                f"{q['explanation']}\n"
            )

        result_text += (
            "\n--------------------------\n"
        )

        section_id = int(
            q["section_id"]
        )

        question_results.append({

            "section_id": section_id,

            "question": q["question"],

            "options": q["options"],

            "correct_answer": correct,

            "user_answer": user_answer,

            "explanation": q["explanation"],

            "topic": q.get(
                "topic",
                f"Section {section_id}"
            ),

            "is_correct": is_correct
        })

    # CRITICAL FIX
    # Prevent empty submissions from affecting adaptive learning

    if answered_questions == 0:

        return (

            "You did not answer any questions.\n\n"

            "Quiz was NOT submitted.\n"

            "Adaptive learning history remains unchanged."
        )

    result_text += (

        f"\nFINAL SCORE: "

        f"{score}/{answered_questions}\n"
    )

    save_payload = {

        "selected_sections": current_sections,

        "score": score,

        "questions": question_results
    }

    try:

        save_response = requests.post(

            SUBMIT_API,

            json=save_payload
        )

        save_data = save_response.json()

        result_text += (

            f"\nSession Saved "

            f"(Session ID: "

            f"{save_data['session_id']})"
        )

    except Exception as e:

        result_text += (

            f"\nFailed to save session: "

            f"{str(e)}"
        )

    if wrong_count > 0:

        result_text += (

            "\n\nWeak areas detected.\n"

            "Adaptive learning will now focus "
            "on your weak sections."
        )

    else:

        result_text += (

            "\n\nExcellent performance!"
        )

    return result_text


with gr.Blocks() as demo:

    gr.Markdown(
        "# PrepStack-Adaptive Document Preparation System"
    )

    with gr.Row():

        section_box = gr.Textbox(

            label="Enter Section Numbers",

            placeholder="Example: 1,2,3"
        )

        num_questions_box = gr.Number(

            label="Questions Per Section",

            value=5,

            precision=0
        )

    with gr.Row():

        load_btn = gr.Button(
            "Generate Quiz"
        )

        adaptive_btn = gr.Button(
            "Generate Adaptive Quiz"
        )

    status_box = gr.Textbox(
        label="Status"
    )

    answer_components = []

    for i in range(MAX_VISIBLE_QUESTIONS):

        radio = gr.Radio(

            choices=[],

            label=f"Question {i+1}",

            visible=False
        )

        answer_components.append(
            radio
        )

    submit_btn = gr.Button(
        "Submit Answers"
    )

    result_box = gr.Textbox(

        label="Results",

        lines=30
    )

    load_btn.click(

        fn=populate_questions,

        inputs=[
            section_box,
            num_questions_box
        ],

        outputs=[
            status_box
        ] + answer_components
    )

    adaptive_btn.click(

        fn=load_adaptive_quiz,

        inputs=[],

        outputs=[
            status_box
        ] + answer_components
    )

    submit_btn.click(

        fn=submit_quiz,

        inputs=answer_components,

        outputs=result_box
    )

demo.launch()