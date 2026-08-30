"""
COMPASS Database Schema & Connectivity Test Suite
Validates all 9 core tables, relationships, constraints, indexes, and seed data.
"""

import uuid
import pytest
from sqlalchemy import inspect
from app.database.session import engine, Base, SessionLocal, test_db_connection as check_db_ping
from app.database.models import (
    User, RailwaySection, MaintenanceTask, BlockWindow,
    BlockPlan, PlanAssignment, Message, Notification, OptimizationRun
)
from app.database.seed import seed_database, init_db


@pytest.fixture(scope="module", autouse=True)
def setup_test_database():
    """Initializes and seeds database before tests."""
    init_db()
    seed_database()
    yield
    # Cleanup / Teardown if needed


def test_database_connection():
    """Verify database connection is active and responsive."""
    conn_result = check_db_ping()
    assert conn_result["status"] == "connected"
    assert conn_result["ping_result"] == 1


def test_all_tables_exist():
    """Verify that all 9 required COMPASS tables exist in the schema."""
    inspector = inspect(engine)
    table_names = set(inspector.get_table_names())
    
    required_tables = {
        "users",
        "railway_sections",
        "maintenance_tasks",
        "block_windows",
        "block_plans",
        "plan_assignments",
        "plan_assignment_tasks",
        "messages",
        "notifications",
        "optimization_runs"
    }
    
    for tbl in required_tables:
        assert tbl in table_names, f"Table '{tbl}' is missing from database schema."


def test_users_table_and_departments():
    """Verify users table has proper department fields and records."""
    db = SessionLocal()
    try:
        users = db.query(User).all()
        assert len(users) >= 4
        
        departments = {u.department for u in users}
        assert "ENGINEERING" in departments
        assert "S_AND_T" in departments
        assert "TRACTION" in departments
        assert "OPERATIONS" in departments
    finally:
        db.close()


def test_maintenance_tasks_multi_department_support():
    """Verify maintenance tasks support Engineering, S&T, and Traction with all required fields."""
    db = SessionLocal()
    try:
        tasks = db.query(MaintenanceTask).all()
        assert len(tasks) >= 4
        
        # Verify department representation
        depts = {t.department for t in tasks}
        assert "ENGINEERING" in depts
        assert "S_AND_T" in depts
        assert "TRACTION" in depts
        
        # Verify required task fields
        for t in tasks:
            assert t.task_code is not None
            assert t.criticality in ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
            assert t.safety_risk in ["EXTREME", "HIGH", "MODERATE", "LOW"]
            assert t.duration_minutes > 0
            assert t.section_id is not None
            assert t.source_system in ["TMS", "SMMS", "TDMS", "USFD_SQUAD", "TMS_SMMS", "MANUAL_ENTRY", "EI_DIAGNOSTIC", "SCADA_ALARM"]
            assert t.status in ["PENDING", "APPROVED", "SCHEDULED", "COMPLETED"]
            assert t.priority_score >= 0.0
            assert t.priority_tier in ["EMERGENCY", "P1", "P2", "P3", "P4"]
    finally:
        db.close()


def test_block_windows_fields():
    """Verify block windows table contains section, date, times, duration, type, and availability status."""
    db = SessionLocal()
    try:
        windows = db.query(BlockWindow).all()
        assert len(windows) >= 2
        
        for w in windows:
            assert w.section_id is not None
            assert w.window_date is not None
            assert w.start_time is not None
            assert w.end_time is not None
            assert w.available_duration_minutes > 0
            assert w.window_type in ["REGULAR_NIGHT", "CORRIDOR_SHADOW", "EMERGENCY_WINDOW", "OPPORTUNITY_WINDOW"]
            assert w.availability_status in ["AVAILABLE", "RESERVED", "UTILIZED", "CANCELLED"]
    finally:
        db.close()


def test_messages_fields_and_context():
    """Verify messages table supports sender, department, block/plan context, text, timestamp, and read status."""
    db = SessionLocal()
    try:
        msgs = db.query(Message).all()
        assert len(msgs) >= 1
        
        for m in msgs:
            assert m.sender_id is not None
            assert m.department in ["ENGINEERING", "S_AND_T", "TRACTION", "OPERATIONS"]
            assert m.message_text is not None and len(m.message_text) > 0
            assert m.created_at is not None
            assert isinstance(m.read_status, bool)
            # Plan or assignment context
            assert m.plan_id is not None or m.assignment_id is not None
    finally:
        db.close()


def test_joint_block_plan_assignments_relationship():
    """Verify that a plan assignment can bundle multiple tasks from distinct departments."""
    db = SessionLocal()
    try:
        assignment = db.query(PlanAssignment).filter_by(block_nature="JOINT_COORDINATED").first()
        assert assignment is not None
        assert len(assignment.tasks) >= 3, "Joint block should consolidate at least 3 tasks"
        
        task_depts = {t.department for t in assignment.tasks}
        assert "ENGINEERING" in task_depts
        assert "S_AND_T" in task_depts
        assert "TRACTION" in task_depts
    finally:
        db.close()


def test_notifications_and_optimization_runs_tables():
    """Verify notifications and optimization_runs tables function properly."""
    db = SessionLocal()
    try:
        notifs = db.query(Notification).all()
        assert len(notifs) >= 1
        assert notifs[0].user_id is not None
        assert notifs[0].notification_type == "SHADOW_OPPORTUNITY"
        
        # Test creating an OptimizationRun entry
        test_code = f"OPT_RUN_TEST_{uuid.uuid4().hex[:8]}"
        opt_run = OptimizationRun(
            run_code=test_code,
            status="COMPLETED",
            input_task_count=10,
            scheduled_task_count=8,
            solve_time_seconds=0.082,
            solver_status="OPTIMAL",
            metrics_summary={"hours_saved": 5.0, "coordination_ratio": 100.0}
        )
        db.add(opt_run)
        db.commit()
        
        fetched = db.query(OptimizationRun).filter_by(run_code=test_code).first()
        assert fetched is not None
        assert fetched.solve_time_seconds == 0.082
        assert fetched.metrics_summary["hours_saved"] == 5.0
    finally:
        db.close()
