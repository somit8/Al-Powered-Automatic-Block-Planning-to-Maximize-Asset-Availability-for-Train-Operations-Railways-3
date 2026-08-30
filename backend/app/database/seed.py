"""
COMPASS Database Initializer & Seeder
Creates all tables and seeds realistic Indian Railways synthetic dataset.
"""

from datetime import datetime, timedelta
from .session import engine, Base, SessionLocal
from .models import (
    User, RailwaySection, MaintenanceTask, BlockWindow,
    BlockPlan, PlanAssignment, Message, Notification, OptimizationRun
)


def init_db():
    """Create all tables in the configured database."""
    Base.metadata.create_all(bind=engine)
    print("Database tables initialized successfully.")


def seed_database():
    """Populates database with synthetic Ghaziabad - Aligarh corridor dataset."""
    init_db()
    db = SessionLocal()

    try:
        # 1. Seed Users
        if db.query(User).count() == 0:
            users = [
                User(
                    id="a0000000-0000-0000-0000-000000000001",
                    email="sr_den_coord@ncr.railnet.gov.in",
                    full_name="Rajesh Sharma, IRSE",
                    designation="Sr. DEN (Coordination)",
                    role="DEPARTMENT_OFFICER",
                    department="ENGINEERING",
                    division="PRAYAGRAJ",
                    zone="NCR"
                ),
                User(
                    id="a0000000-0000-0000-0000-000000000002",
                    email="sr_dste_gzb@ncr.railnet.gov.in",
                    full_name="Priya Varma, IRSSE",
                    designation="Sr. DSTE (Telecom & Signals)",
                    role="DEPARTMENT_OFFICER",
                    department="S_AND_T",
                    division="PRAYAGRAJ",
                    zone="NCR"
                ),
                User(
                    id="a0000000-0000-0000-0000-000000000003",
                    email="sr_dee_trd@ncr.railnet.gov.in",
                    full_name="Amitabh Mukherjee, IRSEE",
                    designation="Sr. DEE (Traction/TRD)",
                    role="DEPARTMENT_OFFICER",
                    department="TRACTION",
                    division="PRAYAGRAJ",
                    zone="NCR"
                ),
                User(
                    id="a0000000-0000-0000-0000-000000000004",
                    email="cpc_control@ncr.railnet.gov.in",
                    full_name="Sanjay Gupta",
                    designation="Chief Power Controller / Dy. COM",
                    role="CONTROLLER",
                    department="OPERATIONS",
                    division="PRAYAGRAJ",
                    zone="NCR"
                )
            ]
            db.add_all(users)
            db.commit()
            print(f"Seeded {len(users)} users.")

        # 2. Seed Railway Sections
        if db.query(RailwaySection).count() == 0:
            sections = [
                RailwaySection(
                    id="b0000000-0000-0000-0000-000000000001",
                    section_code="SEC_GZB_MPE_UP",
                    name="Ghaziabad to Maripat UP Main",
                    from_station_code="GZB",
                    to_station_code="MPE",
                    track_type="UP_MAIN",
                    start_km=0.0,
                    end_km=12.4,
                    length_km=12.4,
                    max_speed_kmph=130,
                    default_headway_min=6,
                    ohe_elementary_section="ES_UP_GZB_MPE"
                ),
                RailwaySection(
                    id="b0000000-0000-0000-0000-000000000002",
                    section_code="SEC_GZB_MPE_DN",
                    name="Ghaziabad to Maripat DOWN Main",
                    from_station_code="GZB",
                    to_station_code="MPE",
                    track_type="DOWN_MAIN",
                    start_km=0.0,
                    end_km=12.4,
                    length_km=12.4,
                    max_speed_kmph=130,
                    default_headway_min=6,
                    ohe_elementary_section="ES_DN_GZB_MPE"
                ),
                RailwaySection(
                    id="b0000000-0000-0000-0000-000000000003",
                    section_code="SEC_BRKY_DER_DN",
                    name="Dadri to Boraki DOWN Main",
                    from_station_code="DER",
                    to_station_code="BRKY",
                    track_type="DOWN_MAIN",
                    start_km=19.8,
                    end_km=25.1,
                    length_km=5.3,
                    max_speed_kmph=130,
                    default_headway_min=6,
                    ohe_elementary_section="ES_DN_DER_BRKY"
                ),
                RailwaySection(
                    id="b0000000-0000-0000-0000-000000000004",
                    section_code="SEC_DKDE_WAIR_DN",
                    name="Dankaur to Wair DOWN Main",
                    from_station_code="DKDE",
                    to_station_code="WAIR",
                    track_type="DOWN_MAIN",
                    start_km=39.5,
                    end_km=49.0,
                    length_km=9.5,
                    max_speed_kmph=130,
                    default_headway_min=6,
                    ohe_elementary_section="ES_DN_DKDE_WAIR"
                ),
                RailwaySection(
                    id="b0000000-0000-0000-0000-000000000005",
                    section_code="SEC_KRJ_SOM_UP",
                    name="Khurja to Somna UP Main",
                    from_station_code="KRJ",
                    to_station_code="SOM",
                    track_type="UP_MAIN",
                    start_km=70.3,
                    end_km=88.6,
                    length_km=18.3,
                    max_speed_kmph=130,
                    default_headway_min=6,
                    ohe_elementary_section="ES_UP_KRJ_SOM"
                )
            ]
            db.add_all(sections)
            db.commit()
            print(f"Seeded {len(sections)} railway sections.")

        # 3. Seed Block Windows
        if db.query(BlockWindow).count() == 0:
            now = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
            windows = [
                BlockWindow(
                    id="c0000000-0000-0000-0000-000000000001",
                    section_id="b0000000-0000-0000-0000-000000000003",
                    window_date=now,
                    start_time=now + timedelta(hours=1, minutes=30),
                    end_time=now + timedelta(hours=4, minutes=30),
                    available_duration_minutes=180,
                    window_type="REGULAR_NIGHT",
                    availability_status="AVAILABLE",
                    primary_track="DOWN_MAIN",
                    remarks="Night cyclic maintenance window behind Goods train platoon"
                ),
                BlockWindow(
                    id="c0000000-0000-0000-0000-000000000002",
                    section_id="b0000000-0000-0000-0000-000000000001",
                    window_date=now,
                    start_time=now + timedelta(hours=2, minutes=0),
                    end_time=now + timedelta(hours=6, minutes=0),
                    available_duration_minutes=240,
                    window_type="REGULAR_NIGHT",
                    availability_status="AVAILABLE",
                    primary_track="UP_MAIN",
                    remarks="GZB-MPE Major BCM Screening Corridor Window"
                )
            ]
            db.add_all(windows)
            db.commit()
            print(f"Seeded {len(windows)} block windows.")

        # 4. Seed Maintenance Tasks
        if db.query(MaintenanceTask).count() == 0:
            tasks = [
                MaintenanceTask(
                    id="d0000000-0000-0000-0000-000000000001",
                    task_code="TASK_ENG_001",
                    department="ENGINEERING",
                    section_id="b0000000-0000-0000-0000-000000000003",
                    title="DUOMATIC Continuous Track Tamping & Alignment",
                    description="P-Way cyclic tamping for ballast consolidation",
                    asset_id="TRK_DER_BRKY_DN_01",
                    asset_type="TRACK_PLAIN",
                    start_km=21.0,
                    end_km=24.5,
                    track_type="DOWN_MAIN",
                    duration_minutes=180,
                    min_duration_minutes=150,
                    criticality="HIGH",
                    safety_risk="MODERATE",
                    overdue_days=14,
                    gmt_accumulated=48.2,
                    tqi_score=42.0,
                    source_system="TMS",
                    status="PENDING",
                    priority_score=82.0,
                    priority_tier="P1",
                    requires_power_block=False,
                    requires_traffic_block=True,
                    requires_st_disconnection=False,
                    is_shadow_eligible=True,
                    co_activity_departments=["S_AND_T", "TRACTION"],
                    machinery_required="DUOMATIC 09-32 CSM Tamping Machine",
                    speed_restriction_after_kmph=75,
                    tsr_duration_hours=24,
                    created_by="a0000000-0000-0000-0000-000000000001"
                ),
                MaintenanceTask(
                    id="d0000000-0000-0000-0000-000000000002",
                    task_code="TASK_ST_001",
                    department="S_AND_T",
                    section_id="b0000000-0000-0000-0000-000000000003",
                    title="Point Machine Overhaul & Digital Axle Counter Head Replacement",
                    description="Drive rod lubrication and sensor recalibration",
                    asset_id="PM_DER_104A",
                    asset_type="POINT_MACHINE",
                    start_km=22.1,
                    end_km=22.8,
                    track_type="DOWN_MAIN",
                    duration_minutes=150,
                    min_duration_minutes=120,
                    criticality="HIGH",
                    safety_risk="HIGH",
                    overdue_days=18,
                    source_system="SMMS",
                    status="PENDING",
                    priority_score=75.0,
                    priority_tier="P2",
                    requires_power_block=False,
                    requires_traffic_block=True,
                    requires_st_disconnection=True,
                    is_shadow_eligible=True,
                    co_activity_departments=["ENGINEERING", "TRACTION"],
                    machinery_required="S&T Tool Van & Testing Jigs",
                    created_by="a0000000-0000-0000-0000-000000000002"
                ),
                MaintenanceTask(
                    id="d0000000-0000-0000-0000-000000000003",
                    task_code="TASK_TRD_001",
                    department="TRACTION",
                    section_id="b0000000-0000-0000-0000-000000000003",
                    title="OHE Cantilever Adjustment & Section Insulator Annual Overhaul",
                    description="Cyclic Annual Overhaul (AOH) of OHE Section Insulator 22/10",
                    asset_id="OHE_DER_BRKY_DN",
                    asset_type="OHE_CANTILEVER",
                    start_km=22.0,
                    end_km=24.0,
                    track_type="DOWN_MAIN",
                    duration_minutes=150,
                    min_duration_minutes=120,
                    criticality="MEDIUM",
                    safety_risk="MODERATE",
                    overdue_days=7,
                    source_system="TDMS",
                    status="PENDING",
                    priority_score=68.0,
                    priority_tier="P2",
                    requires_power_block=True,
                    requires_traffic_block=True,
                    requires_st_disconnection=False,
                    is_shadow_eligible=True,
                    co_activity_departments=["ENGINEERING", "S_AND_T"],
                    machinery_required="8-Wheeler Diesel Tower Wagon (DETC)",
                    created_by="a0000000-0000-0000-0000-000000000003"
                ),
                MaintenanceTask(
                    id="d0000000-0000-0000-0000-000000000004",
                    task_code="TASK_ENG_004",
                    department="ENGINEERING",
                    section_id="b0000000-0000-0000-0000-000000000005",
                    title="USFD Detected Immediate Mother Rail Flaw Cut & AT Weld Insertion",
                    description="Urgent weld crack detected by ultrasonic squad",
                    asset_id="WLD_KRJ_SOM_UP_19",
                    asset_type="TRACK_PLAIN",
                    start_km=79.0,
                    end_km=80.0,
                    track_type="UP_MAIN",
                    duration_minutes=90,
                    min_duration_minutes=75,
                    criticality="CRITICAL",
                    safety_risk="EXTREME",
                    overdue_days=0,
                    source_system="USFD_SQUAD",
                    status="PENDING",
                    priority_score=98.0,
                    priority_tier="EMERGENCY",
                    requires_power_block=False,
                    requires_traffic_block=True,
                    requires_st_disconnection=False,
                    is_shadow_eligible=False,
                    co_activity_departments=[],
                    machinery_required="Flash Butt / Alumino-Thermic Weld Gang Equipment",
                    speed_restriction_after_kmph=30,
                    tsr_duration_hours=12,
                    created_by="a0000000-0000-0000-0000-000000000001"
                )
            ]
            db.add_all(tasks)
            db.commit()
            print(f"Seeded {len(tasks)} maintenance tasks.")

        # 5. Seed Sample Coordinated Block Plan
        if db.query(BlockPlan).count() == 0:
            plan = BlockPlan(
                id="e0000000-0000-0000-0000-000000000001",
                plan_code="PLAN_GZB_ALJN_2026_08_30",
                plan_date=datetime.utcnow().date(),
                status="OPTIMIZED",
                total_blocks=1,
                total_duration_minutes=180,
                hours_saved_by_bundling=5.0,
                coordination_ratio_pct=100.0,
                punctuality_impact_pct=96.3,
                trains_regulated_count=1,
                total_train_delay_minutes=35,
                created_by="a0000000-0000-0000-0000-000000000004"
            )
            db.add(plan)
            db.commit()

            # Seed Plan Assignment (Joint Coordinated Block bundling ENG + ST + TRD)
            assignment = PlanAssignment(
                id="f0000000-0000-0000-0000-000000000001",
                plan_id=plan.id,
                block_window_id="c0000000-0000-0000-0000-000000000001",
                section_id="b0000000-0000-0000-0000-000000000003",
                track_type="DOWN_MAIN",
                start_time=datetime.utcnow().replace(hour=1, minute=30, second=0),
                end_time=datetime.utcnow().replace(hour=4, minute=30, second=0),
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

            # Add tasks to assignment
            task1 = db.query(MaintenanceTask).filter_by(task_code="TASK_ENG_001").first()
            task2 = db.query(MaintenanceTask).filter_by(task_code="TASK_ST_001").first()
            task3 = db.query(MaintenanceTask).filter_by(task_code="TASK_TRD_001").first()
            if task1 and task2 and task3:
                assignment.tasks.extend([task1, task2, task3])
                db.commit()
                print("Seeded joint block assignment with Civil, S&T, and TRD tasks.")

            # Seed Messages
            msg = Message(
                id="g0000000-0000-0000-0000-000000000001",
                sender_id="a0000000-0000-0000-0000-000000000002",
                department="S_AND_T",
                plan_id=plan.id,
                assignment_id=assignment.id,
                message_text="S&T team will replace Point Machine 104A sensor head concurrently during DUOMATIC tamping window.",
                read_status=False
            )
            db.add(msg)
            db.commit()

            # Seed Notification
            notif = Notification(
                id="h0000000-0000-0000-0000-000000000001",
                user_id="a0000000-0000-0000-0000-000000000001",
                title="Joint Block Opportunity Generated",
                body="COMPASS consolidated your Track Tamping request with S&T and TRD in Dadri-Boraki Down Main.",
                notification_type="SHADOW_OPPORTUNITY",
                entity_type="PLAN",
                entity_id=plan.id,
                is_read=False
            )
            db.add(notif)
            db.commit()

            print("Database seeding completed successfully.")

    except Exception as e:
        db.rollback()
        print(f"Error seeding database: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_database()
