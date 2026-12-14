import random
import sqlite3
from datetime import datetime
from pathlib import Path

import pandas as pd

DB_PATH = Path(__file__).resolve().parent.parent / "data" / "leadpilot.db"

STAGES = ["New", "Contacted", "Qualified", "Won", "Lost"]
SOURCES = ["Website", "Referral", "Instagram", "LinkedIn", "Google Ads", "Cold Call", "Event"]


def get_conn():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return sqlite3.connect(DB_PATH)


def init_db():
    with get_conn() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                source TEXT DEFAULT 'Website',
                budget REAL DEFAULT 0,
                company_size INTEGER DEFAULT 1,
                website_minutes REAL DEFAULT 0,
                emails_opened INTEGER DEFAULT 0,
                stage TEXT DEFAULT 'New',
                score INTEGER,
                label TEXT,
                created_at TEXT
            )
            """
        )


def add_lead(name, email="", phone="", source="Website", budget=0,
             company_size=1, website_minutes=0, emails_opened=0, stage="New"):
    with get_conn() as conn:
        conn.execute(
            """INSERT INTO leads
               (name, email, phone, source, budget, company_size,
                website_minutes, emails_opened, stage, created_at)
               VALUES (?,?,?,?,?,?,?,?,?,?)""",
            (name, email, phone, source, float(budget), int(company_size),
             float(website_minutes), int(emails_opened), stage,
             datetime.now().strftime("%Y-%m-%d %H:%M")),
        )


def get_leads() -> pd.DataFrame:
    with get_conn() as conn:
        return pd.read_sql_query("SELECT * FROM leads ORDER BY id DESC", conn)


def update_stages(changes: dict):
    """changes = {lead_id: new_stage}"""
    with get_conn() as conn:
        for lead_id, stage in changes.items():
            conn.execute("UPDATE leads SET stage=? WHERE id=?", (stage, int(lead_id)))


def delete_leads(ids):
    with get_conn() as conn:
        for lead_id in ids:
            conn.execute("DELETE FROM leads WHERE id=?", (int(lead_id),))


def import_csv(df: pd.DataFrame) -> int:
    """Import a DataFrame. Only 'name' is required. Returns rows added."""
    df = df.copy()
    df.columns = [c.strip().lower() for c in df.columns]
    if "name" not in df.columns:
        raise ValueError("CSV must have a 'name' column.")
    defaults = {"email": "", "phone": "", "source": "Website", "budget": 0,
                "company_size": 1, "website_minutes": 0, "emails_opened": 0,
                "stage": "New"}
    for col, val in defaults.items():
        if col not in df.columns:
            df[col] = val
        df[col] = df[col].fillna(val)
    count = 0
    for _, r in df.iterrows():
        if str(r["name"]).strip():
            add_lead(r["name"], r["email"], r["phone"], r["source"], r["budget"],
                     r["company_size"], r["website_minutes"], r["emails_opened"],
                     r["stage"] if r["stage"] in STAGES else "New")
            count += 1
    return count


def seed_demo(n=40):
    first = ["Aarav", "Priya", "Rohan", "Sneha", "Vikram", "Ananya", "Karan", "Meera",
             "Arjun", "Isha", "Neha", "Rahul", "Divya", "Siddharth", "Pooja", "Aditya"]
    last = ["Sharma", "Patil", "Deshmukh", "Joshi", "Kulkarni", "Mehta", "Gupta",
            "Iyer", "Nair", "Singh", "Reddy", "Shah"]
    for _ in range(n):
        name = f"{random.choice(first)} {random.choice(last)}"
        source = random.choice(SOURCES)
        minutes = round(random.uniform(0, 40), 1)
        opened = random.randint(0, 10)
        budget = random.choice([5000, 10000, 25000, 50000, 100000, 250000])
        # Engaged leads are more likely to progress (makes demo data realistic)
        engaged = minutes > 15 or opened > 5
        stage = random.choices(
            STAGES, weights=[1, 2, 3, 4, 1] if engaged else [4, 3, 1, 1, 3])[0]
        add_lead(name, f"{name.split()[0].lower()}{random.randint(1, 99)}@example.com",
                 f"98{random.randint(10000000, 99999999)}", source, budget,
                 random.choice([1, 5, 10, 50, 200]), minutes, opened, stage)