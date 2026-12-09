
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_NAME = BASE_DIR / "ovacare.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME, timeout=30)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def _add_column_if_missing(cursor, table_name, column_name, definition):
    cursor.execute(f"PRAGMA table_info({table_name})")
    existing_columns = [row[1] for row in cursor.fetchall()]

    if column_name not in existing_columns:
        cursor.execute(
            f"ALTER TABLE {table_name} ADD COLUMN {column_name} {definition}"
        )


def _migrate_cycle_table(cursor):
    cursor.execute("PRAGMA table_info(cycle_records)")
    columns = cursor.fetchall()

    period_end_column = next(
        (column for column in columns if column[1] == "period_end"),
        None
    )

    # If period_end is already nullable, no migration is required.
    if period_end_column and period_end_column[3] == 0:
        return

    cursor.execute("""
        CREATE TABLE cycle_records_new (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_start TEXT NOT NULL,
            period_end TEXT,
            cycle_length INTEGER NOT NULL,
            period_length INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        INSERT INTO cycle_records_new
        (id, period_start, period_end, cycle_length, period_length, created_at)
        SELECT id, period_start, period_end, cycle_length,
               period_length, created_at
        FROM cycle_records
    """)

    cursor.execute("DROP TABLE cycle_records")
    cursor.execute(
        "ALTER TABLE cycle_records_new RENAME TO cycle_records"
    )


def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS cycle_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            period_start TEXT NOT NULL,
            period_end TEXT,
            cycle_length INTEGER NOT NULL,
            period_length INTEGER NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Allows ongoing periods to have a NULL end date.
    _migrate_cycle_table(cursor)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS symptom_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT NOT NULL,
            symptom TEXT NOT NULL,
            severity TEXT NOT NULL,
            notes TEXT,
            mood TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS routine_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            record_date TEXT NOT NULL,
            sleep_time TEXT,
            wake_time TEXT,
            sleep_hours REAL,
            water_glasses INTEGER,
            activity TEXT,
            energy_level TEXT,
            notes TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS conversation_threads (
            thread_id TEXT PRIMARY KEY,
            title TEXT NOT NULL DEFAULT 'New Chat',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    _add_column_if_missing(cursor, "symptom_records", "mood", "TEXT")
    _add_column_if_missing(cursor, "routine_records", "energy_level", "TEXT")
    _add_column_if_missing(cursor, "routine_records", "notes", "TEXT")

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_cycle_start
        ON cycle_records(period_start)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_symptom_date
        ON symptom_records(record_date)
    """)

    cursor.execute("""
        CREATE INDEX IF NOT EXISTS idx_routine_date
        ON routine_records(record_date)
    """)

    conn.commit()
    conn.close()


# CYCLE TRACKING

def save_cycle(period_start, period_end, cycle_length, period_length):
    conn = get_connection()

    conn.execute("""
        INSERT INTO cycle_records
        (period_start, period_end, cycle_length, period_length)
        VALUES (?, ?, ?, ?)
    """, (
        period_start,
        period_end,
        cycle_length,
        period_length
    ))

    conn.commit()
    conn.close()


def get_cycle_records():
    conn = get_connection()

    records = conn.execute("""
        SELECT * FROM cycle_records
        ORDER BY period_start DESC, id DESC
    """).fetchall()

    conn.close()
    return records


def update_cycle_end(record_id, period_end):
    conn = get_connection()

    record = conn.execute("""
        SELECT period_start
        FROM cycle_records
        WHERE id = ?
    """, (record_id,)).fetchone()

    if not record:
        conn.close()
        return False

    period_start = record["period_start"]

    if period_end < period_start:
        conn.close()
        raise ValueError("End date cannot be before start date.")

    actual_duration = (
        date_from_string(period_end) -
        date_from_string(period_start)
    ).days + 1

    conn.execute("""
        UPDATE cycle_records
        SET period_end = ?, period_length = ?
        WHERE id = ?
    """, (period_end, actual_duration, record_id))

    conn.commit()
    conn.close()
    return True


def date_from_string(value):
    from datetime import date
    return date.fromisoformat(value)


def delete_cycle_record(record_id):
    conn = get_connection()

    cursor = conn.execute(
        "DELETE FROM cycle_records WHERE id = ?",
        (record_id,)
    )

    deleted = cursor.rowcount
    conn.commit()
    conn.close()

    return deleted


# SYMPTOM TRACKING

def save_symptoms(record_date, symptoms, severity, mood, notes=""):
    conn = get_connection()
    cursor = conn.cursor()

    for symptom in symptoms:
        cursor.execute("""
            INSERT INTO symptom_records
            (record_date, symptom, severity, mood, notes)
            VALUES (?, ?, ?, ?, ?)
        """, (record_date, symptom, severity, mood, notes))

    conn.commit()
    conn.close()


def get_symptom_records():
    conn = get_connection()

    records = conn.execute("""
        SELECT * FROM symptom_records
        ORDER BY record_date DESC, id DESC
    """).fetchall()

    conn.close()
    return records


def delete_symptom_record(record_id):
    conn = get_connection()

    cursor = conn.execute(
        "DELETE FROM symptom_records WHERE id = ?",
        (record_id,)
    )

    deleted = cursor.rowcount
    conn.commit()
    conn.close()

    return deleted


# DAILY WELLNESS

def save_routine(
    record_date,
    sleep_time,
    wake_time,
    sleep_hours,
    water_glasses,
    activity,
    energy_level=None,
    notes=""
):
    conn = get_connection()

    conn.execute("""
        INSERT INTO routine_records
        (record_date, sleep_time, wake_time, sleep_hours,
         water_glasses, activity, energy_level, notes)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    """, (
        record_date,
        sleep_time,
        wake_time,
        sleep_hours,
        water_glasses,
        activity,
        energy_level,
        notes
    ))

    conn.commit()
    conn.close()


def get_routine_records():
    conn = get_connection()

    records = conn.execute("""
        SELECT * FROM routine_records
        ORDER BY record_date DESC, id DESC
    """).fetchall()

    conn.close()
    return records


# CONVERSATION THREADS

def register_thread(thread_id, title="New Chat"):
    conn = get_connection()

    conn.execute("""
        INSERT OR IGNORE INTO conversation_threads (thread_id, title)
        VALUES (?, ?)
    """, (thread_id, title))

    conn.commit()
    conn.close()


def update_thread(thread_id, title=None):
    conn = get_connection()

    if title:
        conn.execute("""
            UPDATE conversation_threads
            SET title = ?, updated_at = CURRENT_TIMESTAMP
            WHERE thread_id = ?
        """, (title[:60], thread_id))
    else:
        conn.execute("""
            UPDATE conversation_threads
            SET updated_at = CURRENT_TIMESTAMP
            WHERE thread_id = ?
        """, (thread_id,))

    conn.commit()
    conn.close()


def get_threads():
    conn = get_connection()

    threads = conn.execute("""
        SELECT thread_id, title, created_at, updated_at
        FROM conversation_threads
        ORDER BY updated_at DESC, created_at DESC
    """).fetchall()

    conn.close()
    return threads
