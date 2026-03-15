"""
SQLAlchemy → pandas DataFrames for the Streamlit dashboard.
"""
import os
import pandas as pd
from sqlalchemy import create_engine, text

_DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./nutriscan.db")
_engine = create_engine(_DATABASE_URL, connect_args={"check_same_thread": False} if "sqlite" in _DATABASE_URL else {})


def get_all_scans() -> pd.DataFrame:
    query = """
        SELECT id, food_class, confidence, calories, protein_g, carbs_g,
               fat_g, fiber_g, sugar_g, scanned_at
        FROM scan_history
        ORDER BY scanned_at DESC
    """
    with _engine.connect() as conn:
        df = pd.read_sql(text(query), conn, parse_dates=["scanned_at"])
    return df


def get_food_distribution(limit: int = 20) -> pd.DataFrame:
    query = f"""
        SELECT food_class, COUNT(*) AS count
        FROM scan_history
        GROUP BY food_class
        ORDER BY count DESC
        LIMIT {limit}
    """
    with _engine.connect() as conn:
        return pd.read_sql(text(query), conn)


def get_daily_scans(days: int = 30) -> pd.DataFrame:
    query = f"""
        SELECT DATE(scanned_at) AS date, COUNT(*) AS count
        FROM scan_history
        GROUP BY DATE(scanned_at)
        ORDER BY date DESC
        LIMIT {days}
    """
    with _engine.connect() as conn:
        df = pd.read_sql(text(query), conn, parse_dates=["date"])
    return df.sort_values("date")


def get_summary() -> dict:
    with _engine.connect() as conn:
        total = conn.execute(text("SELECT COUNT(*) FROM scan_history")).scalar() or 0
        unique = conn.execute(text("SELECT COUNT(DISTINCT food_class) FROM scan_history")).scalar() or 0
        today = conn.execute(
            text("SELECT COUNT(*) FROM scan_history WHERE DATE(scanned_at) = DATE('now')")
        ).scalar() or 0
        top_food_row = conn.execute(
            text("SELECT food_class FROM scan_history GROUP BY food_class ORDER BY COUNT(*) DESC LIMIT 1")
        ).fetchone()
    return {
        "total_scans": total,
        "unique_foods": unique,
        "today_scans": today,
        "most_scanned": top_food_row[0] if top_food_row else "—",
    }
