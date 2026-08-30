"""
COMPASS Reset Demo Data Script
Cleans existing demo records and re-seeds with the deterministic synthetic dataset.
"""

import os
import sys

# Add backend directory and scripts directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))

from app.database.session import SessionLocal, engine, Base
from app.database.models import (
    User, RailwaySection, MaintenanceTask, BlockWindow,
    BlockPlan, PlanAssignment, Message, Notification, OptimizationRun
)
from load_demo_data import load_demo_data_into_db


def reset_and_reload_demo_data():
    print("=== RESETTING COMPASS DEMO DATABASE ===")
    
    db = SessionLocal()
    try:
        # Drop all data from tables in reverse dependency order
        print("Clearing existing records...")
        db.query(Message).delete()
        db.query(Notification).delete()
        db.query(OptimizationRun).delete()
        db.query(PlanAssignment).delete()
        db.query(BlockPlan).delete()
        db.query(MaintenanceTask).delete()
        db.query(BlockWindow).delete()
        db.query(RailwaySection).delete()
        db.query(User).delete()
        db.commit()
        print("[OK] All tables cleared.")
    except Exception as e:
        db.rollback()
        print(f"Notice during table clear: {e}")
    finally:
        db.close()

    # Reload fresh demo data
    load_demo_data_into_db()
    print("=== DEMO RESET & RELOAD COMPLETE ===")


if __name__ == "__main__":
    reset_and_reload_demo_data()
