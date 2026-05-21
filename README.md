# PrepStack — Adaptive Document Preparation System

> AI-powered MCQ generation and adaptive assessment built with Python, FastAPI, Gradio, and Groq LLM.

---

## What is PrepStack?

PrepStack is an intelligent study assistant that turns  a user's PDF study material into interactive multiple-choice quizzes. It learns from user's performance over time, identifies user's weak areas, and automatically generates targeted quizzes to help user improve.

---

## Features

- **PDF Parsing** — Automatically extracts sections from user's uploaded PDF
- **AI-Generated MCQs** — Uses Groq LLM to generate questions dynamically from selected sections
- **Adaptive Learning** — Tracks user's performance and focuses future quizzes on user's weak areas
- **Persistent History** — Stores all quiz sessions, answers, scores, and learning history in SQLite
- **Knowledge Base Snapshots** — Exports iteration outputs as structured JSON files
- **Gradio UI** — Clean, interactive frontend for taking quizzes and viewing results

---

## Tech Stack

| Layer        | Technology          |
|--------------|---------------------|
| Backend API  | FastAPI             |
| Frontend UI  | Gradio              |
| Database     | SQLite + SQLAlchemy |
| LLM Provider | Groq API            |
| Language     | Python              |

---

## Project Structure

```text
prepstack/
│
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── db/
│   │   ├── database.py
│   │   └── session.py
│   ├── models/
│   │   ├── models.py
│   │   └── schemas.py
│   └── services/
│       ├── adaptive_service.py
│       ├── export_service.py
│       ├── llm_service.py
│       └── pdf_parser.py
│
├── data/
│   └── SLATEFALL_DOSSIER.pdf
│
├── outputs/
│   ├── scenario_b_iter1/
│   │   ├── questions_iter1.json
│   │   └── kb_snapshot_iter1.json
│   ├── scenario_b_iter2/
│   │   ├── questions_iter2.json
│   │   └── kb_snapshot_iter2.json
│   └── scenario_b_iter3/
│       ├── questions_iter3.json
│       └── kb_snapshot_iter3.json
│
├── gradio_app.py
├── main.py
├── run_scenario_b.py
├── prepstack.db
├── requirements.txt
├── .env
└── README.md
```

---

## Database Schema

### Session Table

Stores each completed quiz session.

|    Column         |  Type   | Description                |
|-------------------|---------|----------------------------|
|      id           | Integer | Primary key                |
| selected_sections | String  | User selected PDF sections |
|    score          | Integer | Quiz score for the session |

---

### Question Table

Stores every answered MCQ from all quiz sessions.

| Column         | Type    | Description                         |
|----------------|---------|-------------------------------------|
| id             | Integer | Primary key                         |
| session_id     | Integer | Linked quiz session ID              |
| section_id     | Integer | PDF section number                  |
| question       | String  | Generated MCQ question              |
| options        | String  | MCQ answer choices                  |
| correct_answer | String  | Correct answer                      |
| user_answer    | String  | User selected answer                |
| explanation    | String  | Explanation of correct answer       |
| topic          | String  | Section/topic label                 | 
| is_correct     | Boolean | Whether the user answered correctly |

---

## Getting Started

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd prepstack
```

### 2. Create a Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS / Linux:**
```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Set Up Environment Variables

Create a `.env` file in the project root:

```env
GROQ_API_KEY=your_groq_api_key_here
```

---

## Running the App

### Running Order

Follow this order every time you start the project:

```
1. Start FastAPI backend
2. Start Gradio frontend
3. Generate a quiz
4. Submit the quiz
5. Generate an adaptive quiz
6. Export snapshots
```

### Start the Backend

```bash
uvicorn main:app --reload
```

> API available at `http://127.0.0.1:8000`

### Start the Gradio Frontend

```bash
python gradio_app.py
```

---

## API Reference

|     Endpoint               | Method |             Description                 |
|----------------------------|--------|-----------------------------------------|
| `/generate-mcqs`           | `POST` | Generate MCQs from selected sections    |
| `/adaptive-mcqs`           |  `GET` | Fetch adaptive MCQs based on weak areas |
| `/submit-quiz`             | `POST` | Submit quiz answers and record results  |
| `/kb-snapshot`             |  `GET` | Retrieve the knowledge base snapshot    |
| `/export-snapshot/{name}`  | `POST` | Export iteration snapshot to JSON files |

### Generate MCQs

```json
POST /generate-mcqs

{
  "sections": "1,2,3",
  "num_questions": 5
}
```

### Export a Snapshot

```http
POST /export-snapshot/scenario_b_iter1
```

---

## Adaptive Learning — How It Works

PrepStack tracks user's performance across every quiz session and computes a **weakness score** per section:

```
weakness_score = wrong_answers / total_attempts
```

The section with the highest weakness score is automatically selected for user next adaptive quiz — so user always practice exactly where they need it most.

---

## Assessment Scenarios

PrepStack supports multi-iteration assessment workflows. Example — **Scenario B**:

| Iteration   | Sections Covered |
|-------------|------------------|
| Iteration 1 | 5, 8             |
| Iteration 2 | 6, 8, 9          |
| Iteration 3 | 8                |



---

## Running Assessment Scenarios

### Scenario A — Cold Start

1. Start the backend:

```bash
uvicorn main:app --reload
```

2. Start the frontend:

```bash
python gradio_app.py
```

3. Generate a quiz using any two sections.

4. Submit answers.

---

### Scenario B — Adaptive Iterations

#### Iteration 1
- Sections: `5,8`

Export snapshot:

```http
POST /export-snapshot/scenario_b_iter1
```

---

#### Iteration 2
- Sections: `6,8,9`

Export snapshot:

```http
POST /export-snapshot/scenario_b_iter2
```

---

#### Iteration 3
- Section: `8`

Export snapshot:

```http
POST /export-snapshot/scenario_b_iter3
```

Generated files are automatically saved under:

```text
outputs/
```
---

## Access Patterns

### Quiz Generation Flow

```text
PDF Sections
   ↓
LLM MCQ Generation
   ↓
User Quiz Attempt
   ↓
SQLite Persistence
   ↓
Adaptive Weakness Analysis
   ↓
Adaptive MCQ Generation
```



---

## Known Limitations

- MCQ generation is non-deterministic because of LLM temperature variance.
- Adaptive learning currently operates at section level rather than semantic topic clustering.
- Very large PDFs may require optimized chunking strategies.
- Empty quiz submissions are ignored and do not affect adaptive history.

---

## Stack Choices & Reasoning

### FastAPI
Chosen for lightweight REST API development, automatic API documentation, and fast backend performance.

### Gradio
Chosen to rapidly build an interactive frontend without requiring a separate frontend framework.

### SQLite
Chosen because it is lightweight, file-based, easy to configure, and suitable for persistent local storage.

### SQLAlchemy
Chosen for ORM-based database handling and cleaner schema management.

### Groq LLM API
Chosen because it provides fast inference with a free-tier model suitable for MCQ generation tasks.

---

## Notes

- Empty quiz submissions are safely ignored and do not affect score history
- MCQs are generated fresh via the LLM on every request — no cached questions
- Adaptive quizzes improve over time — the more a user quiz, the smarter the targeting gets
- Section numbers correspond to extracted section order from the provided PDF.


---

