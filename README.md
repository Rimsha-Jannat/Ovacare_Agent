
# OvaCare – Phase 1

OvaCare is a Streamlit women's health tracking application with a LangGraph multi-agent assistant.

## Features

- Cycle tracking with SQLite storage
- Symptom tracking with SQLite storage
- Sleep and daily routine tracking with SQLite storage
- Supervisor-routed specialist agents: Cycle, Symptom, Sleep & Routine, and Wellness
- Final response node that combines specialist findings
- LangGraph `thread_id` support
- SQLite checkpoint persistence for conversation state
- Frontend conversation list backed by a SQLite thread registry

## Setup (Windows PowerShell)

### 1. Create a virtual environment

```powershell
python -m venv venv
```

### 2. Activate the environment

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project folder and add your own Groq API key:

```env
GROQ_API_KEY=your_groq_api_key_here
```

Do not upload or share your actual `.env` file or API key.

### 5. Run the application

```powershell
python -m streamlit run app.py
```

The application creates `ovacare.db` and `ovacare_memory.db` automatically beside the Python files.

## Architecture

`START → Supervisor → selected specialist agent(s) → Final Response → END`

The supervisor selects relevant specialists. Specialist nodes read the saved records from `ovacare.db`. The LangGraph SQLite checkpointer stores conversation state in `ovacare_memory.db` using the conversation's `thread_id`.

## Important Note

The assistant provides general wellness information. It does not diagnose conditions, predict a medical outcome, or replace a qualified healthcare professional.
