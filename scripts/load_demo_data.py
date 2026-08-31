"""
COMPASS Demo Data Loader Script
Loads all 20 sections, 200 maintenance tasks, and 150 block windows into the COMPASS database.

DISCLAIMER:
Synthetic demonstration data — not live Indian Railways data.

Usage:
    python scripts/load_demo_data.py [--verbose]
"""

import os
import sys
import argparse
from datetime import datetime, timezone

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.database.session import SessionLocal, engine, Base
from app.database.models import (
    User, RailwaySection, MaintenanceTask, BlockWindow,
    BlockPlan, PlanAssignment, Message, Notification
)
from app.database.synthetic_generator import generate_synthetic_dataset, DISCLAIMER_LABEL


def load_demo_data_into_db(verbose=False):
    print("=" * 70)
    print("LOADING COMPASS DEMO DATA INTO DATABASE")
    print("=" * 70)
    print(f"Disclaimer: {DISCLAIMER_LABEL}")
    print()

    # Ensure tables exist
    Base.metadata.create_all(bind=engine)

    data = generate_synthetic_dataset()
    db = SessionLocal()

    try:
        # 1. Load Users
        for u in data["users"]:
            existing = db.query(User).filter_by(id=u["id"]).first()
            if not existing:
                user_obj = User(
                    id=u["id"],
                    email=u["email"],
                    full_name=u["full_name"],
                    designation=u["designation"],
                    role=u["role"],
                    department=u["department"],
                    division=u["division"],
                    zone=u["zone"]
                )
                db.add(user_obj)
        db.commit()
        if verbose:
            print(f"[OK] Loaded {len(data['users'])} Users")

        # 2. Load Railway Sections
        for s in data["railway_sections"]:
            existing = db.query(RailwaySection).filter_by(id=s["id"]).first()
            if not existing:
                sec_obj = RailwaySection(
                    id=s["id"],
                    section_code=s["section_code"],
                    name=s["name"],
                    from_station_code=s["from_station_code"],
                    to_station_code=s["to_station_code"],
                    track_type=s["track_type"],
                    start_km=s["start_km"],
                    end_km=s["end_km"],
                    length_km=s["length_km"],
                    max_speed_kmph=s["max_speed_kmph"],
                    default_headway_min=s["default_headway_min"],
                    ohe_elementary_section=s["ohe_elementary_section"],
                    coordinates=s.get("coordinates")
                )
                db.add(sec_obj)
        db.commit()
        if verbose:
            print(f"[OK] Loaded {len(data['railway_sections'])} Railway Sections")

        # 3. Load Block Windows
        for w in data["block_windows"]:
            existing = db.query(BlockWindow).filter_by(id=w["id"]).first()
            if not existing:
                win_obj = BlockWindow(
                    id=w["id"],
                    section_id=w["section_id"],
                    window_date=datetime.fromisoformat(w["window_date"]),
                    start_time=datetime.fromisoformat(w["start_time"]),
                    end_time=datetime.fromisoformat(w["end_time"]),
                    available_duration_minutes=w["available_duration_minutes"],
                    window_type=w["window_type"],
                    availability_status=w["availability_status"],
                    primary_track=w["primary_track"],
                    remarks=w.get("remarks")
                )
                db.add(win_obj)
        db.commit()
        if verbose:
            print(f"[OK] Loaded {len(data['block_windows'])} Block Windows")

        # 4. Load Maintenance Tasks
        for t in data["maintenance_tasks"]:
            existing = db.query(MaintenanceTask).filter_by(id=t["id"]).first()
            if not existing:
                task_obj = MaintenanceTask(
                    id=t["id"],
                    task_code=t["task_code"],
                    department=t["department"],
                    section_id=t["section_id"],
                    title=t["title"],
                    description=t["description"],
                    asset_id=t["asset_id"],
                    asset_type=t["asset_type"],
                    start_km=t["start_km"],
                    end_km=t["end_km"],
                    track_type=t["track_type"],
                    duration_minutes=t["duration_minutes"],
                    min_duration_minutes=t["min_duration_minutes"],
                    criticality=t["criticality"],
                    safety_risk=t["safety_risk"],
                    overdue_days=t["overdue_days"],
                    gmt_accumulated=t.get("gmt_accumulated"),
                    tqi_score=t.get("tqi_score"),
                    source_system=t["source_system"],
                    status=t["status"],
                    priority_score=t["priority_score"],
                    priority_tier=t["priority_tier"],
                    priority_explanation=t["priority_explanation"],
                    requires_power_block=t["requires_power_block"],
                    requires_traffic_block=t["requires_traffic_block"],
                    requires_st_disconnection=t["requires_st_disconnection"],
                    is_shadow_eligible=t["is_shadow_eligible"],
                    co_activity_departments=t.get("co_activity_departments", []),
                    machinery_required=t.get("machinery_required"),
                    speed_restriction_after_kmph=t.get("speed_restriction_after_kmph"),
                    tsr_duration_hours=t.get("tsr_duration_hours"),
                    created_by=t.get("created_by")
                )
                db.add(task_obj)
        db.commit()
        if verbose:
            print(f"[OK] Loaded {len(data['maintenance_tasks'])} Maintenance Tasks")

        # 5. Load Sample Block Plan & Joint Assignment
        if db.query(BlockPlan).count() == 0:
            plan = BlockPlan(
                id="9001-0000-0000-0000-000000000001",  # UUID equivalent
                plan_code="PLAN_DEMO_2026_08_31",
                plan_date=datetime.now(timezone.utc).date(),
                status="OPTIMIZED",
                total_blocks=1,
                total_duration_minutes=180,
                hours_saved_by_bundling=5.0,
                coordination_ratio_pct=100.0,
                punctuality_impact_pct=96.3,
                trains_regulated_count=1,
                total_train_delay_minutes=35,
                created_by="0000-0000-0000-0000-000000000004"
            )
            db.add(plan)
            db.commit()

            # Create Joint Coordinated Assignment
            assignment = PlanAssignment(
                id="9101-0000-0000-0000-000000000001",
                plan_id=plan.id,
                block_window_id=data["block_windows"][0]["id"],
                section_id=data["railway_sections"][0]["id"],
                track_type="DOWN_MAIN",
                start_time=datetime.now(timezone.utc).replace(hour=1, minute=30, second=0),
                end_time=datetime.now(timezone.utc).replace(hour=4, minute=30, second=0),
                duration_minutes=180,
                block_nature="JOINT_COORDINATED",
                primary_department="ENGINEERING",
                power_block_active=True,
                traffic_block_active=True,
                st_disconnection_active=True,
                machinery_deployed=["DUOMATIC 09-32 CSM", "Tower Wagon DETC", "S&T Tool Van"],
                caution_speed_kmph=75,
                tsr_duration_hours=24
            )
            db.add(assignment)
            db.commit()

            # Attach 3 tasks (Engineering, S&T, Traction) - only if not already attached
            sample_tasks = db.query(MaintenanceTask).limit(3).all()
            if sample_tasks:
                # Check if tasks are not already attached to avoid duplicate key errors
                existing_task_ids = {t.id for t in assignment.tasks}
                for task in sample_tasks:
                    if task.id not in existing_task_ids:
                        assignment.tasks.append(task)
                db.commit()
            if verbose:
                print("[OK] Loaded sample Joint Coordinated Plan Assignment")

            # Load Message
            msg = Message(
                id="9201-0000-0000-0000-000000000001",
                sender_id="0000-0000-0000-0000-000000000002",
                department="S_AND_T",
                plan_id=plan.id,
                assignment_id=assignment.id,
                message_text="S&T team confirmed simultaneous Point Machine overhaul during DUOMATIC tamping window.",
                read_status=False
            )
            db.add(msg)
            db.commit()

            # Load Notification
            notif = Notification(
                id="9301-0000-0000-0000-000000000001",
                user_id="0000-0000-0000-0000-000000000001",
                title="Joint Block Opportunity Generated",
                body="COMPASS consolidated your Track Tamping request with S&T and TRD in Dadri-Boraki Down Main.",
                notification_type="SHADOW_OPPORTUNITY",
                entity_type="PLAN",
                entity_id=plan.id,
                is_read=False
            )
            db.add(notif)
            db.commit()

        # Summary count
        print("\nDatabase Record Counts:")
        print(f"  * Users in DB: {db.query(User).count()}")
        print(f"  * Railway Sections in DB: {db.query(RailwaySection).count()}")
        print(f"  * Maintenance Tasks in DB: {db.query(MaintenanceTask).count()}")
        print(f"  * Block Windows in DB: {db.query(BlockWindow).count()}")
        print(f"  * Block Plans in DB: {db.query(BlockPlan).count()}")
        print(f"  * Plan Assignments in DB: {db.query(PlanAssignment).count()}")
        print("=" * 70)
        print("DATABASE LOAD COMPLETE")
        print("=" * 70)

    except Exception as e:
        db.rollback()
        print(f"Error loading demo data: {e}")
        raise
    finally:
        db.close()


def main():
    parser = argparse.ArgumentParser(
        description="Load synthetic demonstration data into the COMPASS database"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed progress"
    )
    args = parser.parse_args()
    load_demo_data_into_db(verbose=args.verbose)


if __name__ == "__main__":
    main()