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

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
```

Open `.env` and add your own Groq API key. Do not upload or share `.env`.

Run the application from this project folder:

```powershell
python -m streamlit run app.py
```

The application creates `ovacare.db` and `ovacare_memory.db` automatically beside the Python files.

## Architecture

`START → Supervisor → selected specialist agent(s) → Final Response → END`

The supervisor selects relevant specialists. Specialist nodes read the saved records from `ovacare.db`. The LangGraph SQLite checkpointer stores conversation state in `ovacare_memory.db` using the conversation's `thread_id`.

## Important note

The assistant provides general wellness information. It does not diagnose conditions, predict a medical outcome, or replace a qualified healthcare professional.
