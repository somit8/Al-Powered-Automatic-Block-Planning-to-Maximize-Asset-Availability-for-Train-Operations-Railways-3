"""
COMPASS Demo Data Reset Script
Clears all synthetic demonstration data from the COMPASS database.

DISCLAIMER:
Synthetic demonstration data — not live Indian Railways data.

Usage:
    python scripts/reset_demo_data.py [--confirm] [--verbose]
"""

import os
import sys
import argparse
from datetime import datetime

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from sqlalchemy import text
from app.database.session import SessionLocal, engine, Base
from app.database.models import (
    User, RailwaySection, MaintenanceTask, BlockWindow,
    BlockPlan, PlanAssignment, Message, Notification,
    OptimizationRun, plan_assignment_tasks
)


def count_all_records(db) -> dict:
    """Count all records in each table."""
    return {
        "users": db.query(User).count(),
        "railway_sections": db.query(RailwaySection).count(),
        "maintenance_tasks": db.query(MaintenanceTask).count(),
        "block_windows": db.query(BlockWindow).count(),
        "block_plans": db.query(BlockPlan).count(),
        "plan_assignments": db.query(PlanAssignment).count(),
        "plan_assignment_tasks": db.execute(
            text("SELECT COUNT(*) FROM plan_assignment_tasks")
        ).scalar(),
        "messages": db.query(Message).count(),
        "notifications": db.query(Notification).count(),
        "optimization_runs": db.query(OptimizationRun).count()
    }


def reset_demo_data(confirm: bool = False, verbose: bool = False):
    """Reset all demo data from the database."""
    print("=" * 70)
    print("COMPASS DEMO DATA RESET")
    print("=" * 70)
    print()

    # Count records before reset
    db = SessionLocal()
    try:
        counts_before = count_all_records(db)
        total_records = sum(counts_before.values())

        print("Current database state:")
        for table, count in counts_before.items():
            print(f"  {table:30s}: {count:4d} records")
        print(f"  {'TOTAL':30s}: {total_records:4d} records")
        print()

        if total_records == 0:
            print("[INFO] Database is already empty. No reset needed.")
            return 0

        # Prompt for confirmation if not provided
        if not confirm:
            response = input(f"Are you sure you want to delete {total_records} records? (yes/no): ")
            if response.lower() not in ("yes", "y"):
                print("[CANCELLED] Reset aborted by user.")
                return 1

        print("Resetting demo data...")
        print()

        # Delete in order to respect foreign key constraints
        # 1. Delete join table records first
        if verbose:
            print("  Clearing plan_assignment_tasks join table...")
        db.execute(text("DELETE FROM plan_assignment_tasks"))
        db.commit()

        # 2. Delete child tables (those with foreign keys)
        if verbose:
            print("  Deleting optimization_runs...")
        db.query(OptimizationRun).delete()

        if verbose:
            print("  Deleting notifications...")
        db.query(Notification).delete()

        if verbose:
            print("  Deleting messages...")
        db.query(Message).delete()

        if verbose:
            print("  Deleting plan_assignments...")
        db.query(PlanAssignment).delete()

        if verbose:
            print("  Deleting block_plans...")
        db.query(BlockPlan).delete()

        if verbose:
            print("  Deleting maintenance_tasks...")
        db.query(MaintenanceTask).delete()

        if verbose:
            print("  Deleting block_windows...")
        db.query(BlockWindow).delete()

        db.commit()

        # 3. Delete parent tables
        if verbose:
            print("  Deleting railway_sections...")
        db.query(RailwaySection).delete()

        if verbose:
            print("  Deleting users...")
        db.query(User).delete()

        db.commit()

        # Count records after reset
        counts_after = count_all_records(db)
        total_after = sum(counts_after.values())

        print()
        print("Database state after reset:")
        for table, count in counts_after.items():
            print(f"  {table:30s}: {count:4d} records")
        print(f"  {'TOTAL':30s}: {total_after:4d} records")
        print()

        if total_after == 0:
            print("[SUCCESS] All demo data has been cleared from the database.")
        else:
            print("[WARNING] Some records remain. This may be expected for non-demo data.")
            return 2

        print()
        print("=" * 70)
        return 0

    except Exception as e:
        db.rollback()
        print(f"[ERROR] Reset failed: {e}")
        raise
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(
        description="Reset all synthetic demonstration data from the COMPASS database"
    )
    parser.add_argument(
        "--confirm", "-y",
        action="store_true",
        help="Skip confirmation prompt"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed progress"
    )
    args = parser.parse_args()

    return reset_demo_data(confirm=args.confirm, verbose=args.verbose)


if __name__ == "__main__":
    sys.exit(main())
