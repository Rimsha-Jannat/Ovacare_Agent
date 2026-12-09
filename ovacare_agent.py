
import sqlite3
import re
from pathlib import Path
from datetime import date, timedelta
from typing import Annotated, TypedDict
from uuid import uuid4

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage, BaseMessage, HumanMessage, AIMessage
)
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.checkpoint.sqlite import SqliteSaver

from database import init_db, register_thread, update_thread, get_threads


# 1. PROJECT PATHS

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

DB_NAME = BASE_DIR / "ovacare.db"
MEMORY_DB = BASE_DIR / "ovacare_memory.db"


# 2. GROQ LLM

llm = ChatGroq(
    model="openai/gpt-oss-120b",
    temperature=0.3
)


# 3. SHARED STATE

class OvaCareState(TypedDict):
    messages: Annotated[list[BaseMessage], add_messages]
    remaining_agents: list[str]
    agent_results: list[str]


# 4. HELPER FUNCTIONS

def get_latest_user_message(messages):
    for message in reversed(messages):
        if isinstance(message, HumanMessage):
            return str(message.content)
    return ""


def is_delay_question(question):
    question = question.lower()

    return bool(re.search(
        r"\b(delay(?:ed)?|late|lateness|irregular|missed period)\b"
        r"|why.{0,30}period|period.{0,30}why",
        question
    ))


def get_db_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn


def get_cycle_records():
    conn = get_db_connection()

    try:
        return conn.execute("""
            SELECT * FROM cycle_records
            ORDER BY period_start DESC LIMIT 5
        """).fetchall()
    finally:
        conn.close()


def get_routine_records(start=None, end=None):
    conn = get_db_connection()

    try:
        if start and end:
            return conn.execute("""
                SELECT * FROM routine_records
                WHERE date(record_date) BETWEEN ? AND ?
                ORDER BY record_date
            """, (str(start), str(end))).fetchall()

        return conn.execute("""
            SELECT * FROM routine_records
            ORDER BY record_date DESC LIMIT 10
        """).fetchall()

    finally:
        conn.close()


# 5. DELAY WINDOW

def get_delay_window():
    records = get_cycle_records()

    if len(records) < 2:
        return None

    previous = records[1]
    latest = records[0]

    if not previous["cycle_length"]:
        return None

    previous_start = date.fromisoformat(
        previous["period_start"][:10]
    )

    latest_start = date.fromisoformat(
        latest["period_start"][:10]
    )

    expected = previous_start + timedelta(
        days=int(previous["cycle_length"])
    )

    end = latest_start - timedelta(days=1)

    if expected > end:
        return None

    return expected, end


# 6. CYCLE ANALYSIS

def get_cycle_analysis():
    records = get_cycle_records()

    if not records:
        return "No cycle records available."

    today = date.today()
    latest = records[0]

    latest_start = date.fromisoformat(
        latest["period_start"][:10]
    )

    result = f"Today's date: {today}\n"
    result += f"Latest period started: {latest_start}\n"
    result += f"Latest period end: {latest['period_end'] or 'Ongoing'}\n"

    if len(records) >= 2:
        previous = records[1]

        previous_start = date.fromisoformat(
            previous["period_start"][:10]
        )

        actual_days = (latest_start - previous_start).days

        result += f"Previous period started: {previous_start}\n"
        result += f"Recorded cycle gap: {actual_days} days\n"

        if previous["cycle_length"]:
            expected = previous_start + timedelta(
                days=int(previous["cycle_length"])
            )

            difference = (latest_start - expected).days

            result += f"Expected next period: {expected}\n"
            result += f"Difference from estimate: {difference} days\n"

    return result


# 7. HEALTH INFORMATION

def get_health_context(agent_type="all", delay_question=False):
    window = get_delay_window() if delay_question else None

    conn = get_db_connection()
    cursor = conn.cursor()

    context = ""

    try:
        if agent_type in ["cycle", "all"]:
            records = cursor.execute("""
                SELECT * FROM cycle_records
                ORDER BY period_start DESC LIMIT 5
            """).fetchall()

            context += "\nCYCLE RECORDS:\n"

            for r in records:
                context += (
                    f"Period: {r['period_start']} to "
                    f"{r['period_end'] or 'Ongoing'}, "
                    f"Cycle length: {r['cycle_length']}, "
                    f"Period duration: {r['period_length']}\n"
                )

            if not records:
                context += "No cycle records available.\n"

        if agent_type in ["symptom", "all"]:
            if window:
                start, end = window

                records = cursor.execute("""
                    SELECT * FROM symptom_records
                    WHERE date(record_date) BETWEEN ? AND ?
                    ORDER BY record_date
                """, (str(start), str(end))).fetchall()

                context += f"\nHISTORICAL SYMPTOMS ({start} to {end}):\n"

            else:
                records = cursor.execute("""
                    SELECT * FROM symptom_records
                    ORDER BY record_date DESC LIMIT 10
                """).fetchall()

                context += "\nRECENT SYMPTOM RECORDS:\n"

            for r in records:
                context += (
                    f"Date: {r['record_date']}, "
                    f"Symptom: {r['symptom']}, "
                    f"Severity: {r['severity']}, "
                    f"Mood: {r['mood'] or 'Not recorded'}, "
                    f"Notes: {r['notes'] or 'None'}\n"
                )

            if not records:
                context += "No symptom records found for this period.\n"

        if agent_type in ["sleep", "wellness", "all"]:
            if window:
                start, end = window

                records = cursor.execute("""
                    SELECT * FROM routine_records
                    WHERE date(record_date) BETWEEN ? AND ?
                    ORDER BY record_date
                """, (str(start), str(end))).fetchall()

                context += (
                    f"\nHISTORICAL SLEEP AND ROUTINE "
                    f"({start} to {end}):\n"
                )

            else:
                records = cursor.execute("""
                    SELECT * FROM routine_records
                    ORDER BY record_date DESC LIMIT 10
                """).fetchall()

                context += "\nRECENT SLEEP AND DAILY ROUTINE:\n"

            for r in records:
                context += (
                    f"Date: {r['record_date']}, "
                    f"Sleep: {r['sleep_hours']} hours, "
                    f"Water: {r['water_glasses']} glasses, "
                    f"Activity: {r['activity']}, "
                    f"Energy: {r['energy_level'] or 'Not recorded'}, "
                    f"Notes: {r['notes'] or 'None'}\n"
                )

            if not records:
                context += "No routine records found for this period.\n"

        if delay_question and not window:
            context += (
                "\nA historical delay window could not be calculated "
                "from the available cycle records.\n"
            )

        return context

    finally:
        conn.close()


# 8. SUPERVISOR AGENT

def supervisor_agent(state: OvaCareState):
    question = get_latest_user_message(state["messages"])

    if is_delay_question(question):
        return {
            "remaining_agents": [
                "cycle", "sleep", "wellness", "symptom"
            ],
            "agent_results": []
        }

    prompt = f"""
You are OvaCare's Supervisor Agent.

Available agents:
- cycle: Period dates and cycle history.
- symptom: Symptoms and severity.
- sleep: Sleep and daily routine.
- wellness: General wellness and lifestyle.

Select only relevant agents.
Multiple agents are allowed.
For greetings and general wellness, select wellness.

Return ONLY agent IDs separated by commas.

User question: {question}
"""

    response = llm.invoke([SystemMessage(content=prompt)])
    selection = str(response.content).lower()

    agents = ["cycle", "symptom", "sleep", "wellness"]

    selected = [
        agent for agent in agents
        if re.search(rf"\b{agent}\b", selection)
    ]

    return {
        "remaining_agents": selected or ["wellness"],
        "agent_results": []
    }


# 9. SPECIALIST AGENTS

def run_specialist_agent(state, agent_type):
    information = {
        "cycle": (
            "Cycle Tracking Agent",
            "Analyze period dates, cycle length and period history."
        ),
        "symptom": (
            "Symptom Tracking Agent",
            "Analyze recorded symptoms, severity and mood."
        ),
        "sleep": (
            "Sleep and Routine Agent",
            "Analyze recorded sleep duration and daily routine."
        ),
        "wellness": (
            "Wellness Agent",
            "Analyze recorded lifestyle and wellness information."
        )
    }

    name, description = information[agent_type]

    question = get_latest_user_message(state["messages"])
    delay_question = is_delay_question(question)

    health_context = get_health_context(
        agent_type, delay_question
    )

    cycle_data = (
        get_cycle_analysis()
        if delay_question else "Not required."
    )

    prompt = f"""
You are the {name} of OvaCare.

Responsibility:
{description}

SAVED HEALTH RECORDS:
{health_context}

VERIFIED CYCLE ANALYSIS:
{cycle_data}

USER QUESTION:
{question}

Rules:
- Analyze only the records provided.
- Mention actual dates and recorded patterns.
- Never invent missing records or lifestyle changes.
- Do not assume stress, illness or weight changes without records.
- Do not use one day's routine to explain an entire delayed cycle.
- Possible associations are not proof of a cause.
- If records are insufficient, clearly say so.
- Do not diagnose or prescribe medicines.
- Answer the user's actual question.
"""

    response = llm.invoke([SystemMessage(content=prompt)])

    return {
        "agent_results": state.get("agent_results", []) + [
            f"{name} Findings:\n{response.content}"
        ],
        "remaining_agents": state.get("remaining_agents", [])[1:]
    }


def cycle_agent(state):
    return run_specialist_agent(state, "cycle")


def symptom_agent(state):
    return run_specialist_agent(state, "symptom")


def sleep_agent(state):
    return run_specialist_agent(state, "sleep")


def wellness_agent(state):
    return run_specialist_agent(state, "wellness")


# 10. CONDITIONAL ROUTING

def route_to_next_agent(state):
    remaining = state.get("remaining_agents", [])

    if not remaining:
        return "final_response"

    return remaining[0] + "_agent"


# 11. FINAL RESPONSE

def final_response(state):
    question = get_latest_user_message(state["messages"])

    # Verified, concise response for period-delay questions
    if is_delay_question(question):
        records = get_cycle_records()

        if len(records) < 2:
            answer = (
                "### Your Cycle Analysis 🌸\n\n"
                "There are not enough period records to calculate "
                "your cycle gap or expected period date. "
                "Please add another period record so I can compare your cycles."
            )

            return {
                "messages": [AIMessage(content=answer)]
            }

        latest = records[0]
        previous = records[1]

        latest_start = date.fromisoformat(
            latest["period_start"][:10]
        )

        previous_start = date.fromisoformat(
            previous["period_start"][:10]
        )

        actual_days = (latest_start - previous_start).days

        answer = "### Your Cycle Analysis 🌸\n\n"

        answer += (
            f"Your previous period started on **{previous_start}**, "
            f"and your latest period started on **{latest_start}**. "
            f"This gives a recorded cycle gap of **{actual_days} days**.\n\n"
        )

        if previous["cycle_length"]:
            cycle_length = int(previous["cycle_length"])

            expected = previous_start + timedelta(days=cycle_length)
            difference = (latest_start - expected).days

            answer += (
                f"Based on your previously recorded **{cycle_length}-day "
                f"cycle length**, your next period was estimated for "
                f"**{expected}**.\n\n"
            )

            if difference > 0:
                answer += (
                    f"Your period started **{difference} days later** "
                    "than that estimate.\n\n"
                )
            elif difference < 0:
                answer += (
                    f"Your period started **{abs(difference)} days earlier** "
                    "than that estimate.\n\n"
                )
            else:
                answer += "Your period started on the estimated date.\n\n"

            end = latest_start - timedelta(days=1)

            if expected <= end:
                routine_records = get_routine_records(expected, end)

                answer += "### Sleep & Daily Routine Analysis\n\n"

                if routine_records:
                    answer += (
                        f"I found {len(routine_records)} routine "
                        f"record(s) between {expected} and {end}:\n\n"
                    )

                    for r in routine_records:
                        answer += (
                            f"- **{r['record_date']}**: "
                            f"{r['sleep_hours']} hours of sleep, "
                            f"{r['water_glasses']} glasses of water, "
                            f"activity: {r['activity'] or 'Not recorded'}.\n"
                        )

                    answer += (
                        "\nThese records may help identify patterns, "
                        "but they cannot establish the medical cause "
                        "of a delayed period.\n\n"
                    )

                else:
                    answer += (
                        f"No routine records were available between "
                        f"{expected} and {end}.\n\n"
                        "Therefore, I cannot determine whether sleep "
                        "or daily routine changes contributed to the delay.\n\n"
                    )

                latest_routine_records = get_routine_records()

                if latest_routine_records:
                    r = latest_routine_records[0]

                    routine_date = date.fromisoformat(
                        r["record_date"][:10]
                    )

                    if routine_date > end:
                        answer += (
                            f"Your latest routine record on **{routine_date}** "
                            f"shows {r['sleep_hours']} hours of sleep, "
                            f"{r['water_glasses']} glasses of water, and "
                            f"{r['activity'] or 'no activity recorded'}. "
                            "This single record cannot explain the preceding delay.\n\n"
                        )

            else:
                answer += (
                    "There is no delayed interval to compare with "
                    "routine records for this cycle.\n\n"
                )

        else:
            answer += (
                "A previous cycle length is unavailable, so an "
                "expected period date cannot be calculated.\n\n"
            )

        answer += (
            "### Recommendations\n\n"
            "- Continue recording daily sleep hours and routine.\n"
            "- Track symptoms and period dates consistently.\n"
            "- If pregnancy is possible, consider a pregnancy test.\n"
            "- If long or irregular cycles continue, consult a healthcare professional.\n\n"
            "**Important:** Available records show the cycle gap, "
            "but they do not establish its medical cause."
        )

        return {
            "messages": [AIMessage(content=answer)]
        }

    # Normal response for other questions
    findings = "\n\n".join(state.get("agent_results", []))

    prompt = f"""
You are OvaCare, a friendly women's health assistant.

USER QUESTION:
{question}

SPECIALIST FINDINGS:
{findings}

Rules:
- Answer the actual question directly.
- Use only available saved health records.
- Never invent personal information.
- Keep answers concise and easy to understand.
- Do not diagnose or prescribe medicines.
- Recommend professional medical advice when appropriate.
"""

    response = llm.invoke(
        [SystemMessage(content=prompt)] + state["messages"]
    )

    return {
        "messages": [AIMessage(content=str(response.content))]
    }


# 12. BUILD LANGGRAPH

builder = StateGraph(OvaCareState)

builder.add_node("supervisor", supervisor_agent)
builder.add_node("cycle_agent", cycle_agent)
builder.add_node("symptom_agent", symptom_agent)
builder.add_node("sleep_agent", sleep_agent)
builder.add_node("wellness_agent", wellness_agent)
builder.add_node("final_response", final_response)

builder.add_edge(START, "supervisor")

route_map = {
    "cycle_agent": "cycle_agent",
    "symptom_agent": "symptom_agent",
    "sleep_agent": "sleep_agent",
    "wellness_agent": "wellness_agent",
    "final_response": "final_response"
}

builder.add_conditional_edges(
    "supervisor", route_to_next_agent, route_map
)

for agent in [
    "cycle_agent",
    "symptom_agent",
    "sleep_agent",
    "wellness_agent"
]:
    builder.add_conditional_edges(
        agent, route_to_next_agent, route_map
    )

builder.add_edge("final_response", END)


# 13. SQLITE CHECKPOINTER

memory_connection = sqlite3.connect(
    str(MEMORY_DB),
    check_same_thread=False,
    timeout=30
)

memory_connection.execute("PRAGMA journal_mode=WAL")
memory_connection.execute("PRAGMA busy_timeout=30000")

init_db()

checkpointer = SqliteSaver(memory_connection)
checkpointer.setup()

ovacare_graph = builder.compile(checkpointer=checkpointer)


def sync_existing_checkpoint_threads():
    try:
        cursor = memory_connection.cursor()
        cursor.execute("SELECT DISTINCT thread_id FROM checkpoints")

        saved_ids = [row[0] for row in cursor.fetchall()]

        known_ids = {
            row["thread_id"] for row in get_threads()
        }

        for saved_id in saved_ids:
            if saved_id not in known_ids:
                register_thread(saved_id, "Previous Conversation")

    except sqlite3.Error:
        return


sync_existing_checkpoint_threads()


# 14. THREAD MANAGEMENT

def create_thread_id():
    thread_id = str(uuid4())
    register_thread(thread_id)
    return thread_id


def get_ovacare_response(message, thread_id):
    if not thread_id:
        raise ValueError("A valid conversation thread ID is required.")

    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    result = ovacare_graph.invoke(
        {
            "messages": [message],
            "remaining_agents": [],
            "agent_results": []
        },
        config=config
    )

    content = result["messages"][-1].content

    threads = {
        row["thread_id"]: row["title"]
        for row in get_threads()
    }

    title = threads.get(thread_id, "New Chat")

    if title == "New Chat" and isinstance(message.content, str):
        clean_title = " ".join(message.content.split())[:55]
        update_thread(thread_id, title=clean_title or "New Chat")
    else:
        update_thread(thread_id)

    if isinstance(content, str):
        return content

    if isinstance(content, list):
        parts = [
            part if isinstance(part, str)
            else part.get("text", "")
            for part in content
            if isinstance(part, str)
            or (
                isinstance(part, dict)
                and part.get("type") == "text"
            )
        ]

        return "\n".join(parts)

    return str(content)


# 15. CONVERSATION HISTORY

def get_conversation_history(thread_id):
    config = {
        "configurable": {
            "thread_id": thread_id
        }
    }

    state = ovacare_graph.get_state(config)

    if state.values:
        return state.values.get("messages", [])

    return []