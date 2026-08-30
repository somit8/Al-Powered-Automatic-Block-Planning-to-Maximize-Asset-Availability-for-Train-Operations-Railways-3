"""
COMPASS SQLAlchemy Database ORM Models
Defines all 9 core tables: Users, Railway Sections, Maintenance Tasks, Block Windows,
Block Plans, Plan Assignments, Messages, Notifications, and Optimization Runs.
"""

import uuid
from datetime import datetime
from sqlalchemy import (
    Column, String, Text, Integer, Float, Boolean, DateTime,
    ForeignKey, Table, JSON
)
from sqlalchemy.orm import relationship
from .session import Base


def generate_uuid() -> str:
    return str(uuid.uuid4())


# M2M Join Table for Joint Plan Assignments & Tasks
plan_assignment_tasks = Table(
    "plan_assignment_tasks",
    Base.metadata,
    Column("assignment_id", String(36), ForeignKey("plan_assignments.id", ondelete="CASCADE"), primary_key=True),
    Column("task_id", String(36), ForeignKey("maintenance_tasks.id", ondelete="CASCADE"), primary_key=True),
    Column("is_primary_task", Boolean, default=True),
    Column("created_at", DateTime, default=datetime.utcnow)
)


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    email = Column(String(255), unique=True, nullable=False, index=True)
    full_name = Column(String(255), nullable=False)
    designation = Column(String(100), nullable=True)
    role = Column(String(50), nullable=False, default="DEPARTMENT_OFFICER")
    department = Column(String(50), nullable=False, index=True)  # ENGINEERING, S_AND_T, TRACTION, OPERATIONS
    division = Column(String(50), default="PRAYAGRAJ")
    zone = Column(String(50), default="NCR")
    phone = Column(String(20), nullable=True)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    created_tasks = relationship("MaintenanceTask", back_populates="creator")
    sent_messages = relationship("Message", back_populates="sender")
    notifications = relationship("Notification", back_populates="user")


class RailwaySection(Base):
    __tablename__ = "railway_sections"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    section_code = Column(String(50), unique=True, nullable=False, index=True)
    name = Column(String(255), nullable=False)
    from_station_code = Column(String(10), nullable=False)
    to_station_code = Column(String(10), nullable=False)
    track_type = Column(String(50), nullable=False, index=True)  # UP_MAIN, DOWN_MAIN, THIRD_LINE, etc.
    start_km = Column(Float, nullable=False)
    end_km = Column(Float, nullable=False)
    length_km = Column(Float, nullable=False)
    max_speed_kmph = Column(Integer, default=130)
    default_headway_min = Column(Integer, default=6)
    ohe_elementary_section = Column(String(100), nullable=True)
    is_electrified = Column(Boolean, default=True)
    has_automatic_signaling = Column(Boolean, default=True)
    division = Column(String(50), default="PRAYAGRAJ")
    zone = Column(String(50), default="NCR")
    coordinates = Column(JSON, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    tasks = relationship("MaintenanceTask", back_populates="section")
    windows = relationship("BlockWindow", back_populates="section")
    assignments = relationship("PlanAssignment", back_populates="section")


class MaintenanceTask(Base):
    __tablename__ = "maintenance_tasks"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    task_code = Column(String(50), unique=True, nullable=False, index=True)
    department = Column(String(50), nullable=False, index=True)  # ENGINEERING, S_AND_T, TRACTION
    section_id = Column(String(36), ForeignKey("railway_sections.id", ondelete="RESTRICT"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    description = Column(Text, nullable=True)
    
    asset_id = Column(String(100), nullable=False)
    asset_type = Column(String(100), nullable=False)
    start_km = Column(Float, nullable=False)
    end_km = Column(Float, nullable=False)
    track_type = Column(String(50), nullable=False)
    
    duration_minutes = Column(Integer, nullable=False)
    min_duration_minutes = Column(Integer, nullable=False)
    earliest_start_time = Column(DateTime, nullable=True)
    latest_finish_time = Column(DateTime, nullable=True)
    
    criticality = Column(String(50), default="HIGH")
    safety_risk = Column(String(50), default="MODERATE")
    overdue_days = Column(Integer, default=0)
    gmt_accumulated = Column(Float, nullable=True)
    tqi_score = Column(Float, nullable=True)
    source_system = Column(String(50), default="TMS_SMMS")
    
    status = Column(String(50), nullable=False, default="PENDING", index=True)
    priority_score = Column(Float, nullable=False, default=50.0, index=True)
    priority_tier = Column(String(50), nullable=False, default="P2")
    priority_explanation = Column(Text, nullable=True)
    
    requires_power_block = Column(Boolean, default=False)
    requires_traffic_block = Column(Boolean, default=True)
    requires_st_disconnection = Column(Boolean, default=False)
    is_shadow_eligible = Column(Boolean, default=True, index=True)
    co_activity_departments = Column(JSON, default=list)
    
    machinery_required = Column(String(255), nullable=True)
    speed_restriction_after_kmph = Column(Integer, nullable=True)
    tsr_duration_hours = Column(Integer, nullable=True)
    
    created_by = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    section = relationship("RailwaySection", back_populates="tasks")
    creator = relationship("User", back_populates="created_tasks")
    assignments = relationship("PlanAssignment", secondary=plan_assignment_tasks, back_populates="tasks")


class BlockWindow(Base):
    __tablename__ = "block_windows"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    section_id = Column(String(36), ForeignKey("railway_sections.id", ondelete="RESTRICT"), nullable=False, index=True)
    window_date = Column(DateTime, nullable=False, index=True)
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    available_duration_minutes = Column(Integer, nullable=False)
    window_type = Column(String(50), nullable=False, default="REGULAR_NIGHT")
    availability_status = Column(String(50), nullable=False, default="AVAILABLE", index=True)
    primary_track = Column(String(50), nullable=False)
    remarks = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    section = relationship("RailwaySection", back_populates="windows")
    assignments = relationship("PlanAssignment", back_populates="block_window")


class BlockPlan(Base):
    __tablename__ = "block_plans"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    plan_code = Column(String(50), unique=True, nullable=False, index=True)
    plan_date = Column(DateTime, nullable=False, index=True)
    status = Column(String(50), nullable=False, default="DRAFT", index=True)
    
    total_blocks = Column(Integer, default=0)
    total_duration_minutes = Column(Integer, default=0)
    hours_saved_by_bundling = Column(Float, default=0.0)
    coordination_ratio_pct = Column(Float, default=0.0)
    punctuality_impact_pct = Column(Float, default=100.0)
    trains_regulated_count = Column(Integer, default=0)
    total_train_delay_minutes = Column(Integer, default=0)
    
    created_by = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approved_by = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    approval_timestamp = Column(DateTime, nullable=True)
    approval_notes = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    assignments = relationship("PlanAssignment", back_populates="plan", cascade="all, delete-orphan")
    messages = relationship("Message", back_populates="plan")
    optimization_runs = relationship("OptimizationRun", back_populates="plan")


class PlanAssignment(Base):
    __tablename__ = "plan_assignments"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    plan_id = Column(String(36), ForeignKey("block_plans.id", ondelete="CASCADE"), nullable=False, index=True)
    block_window_id = Column(String(36), ForeignKey("block_windows.id", ondelete="SET NULL"), nullable=True)
    section_id = Column(String(36), ForeignKey("railway_sections.id", ondelete="RESTRICT"), nullable=False, index=True)
    track_type = Column(String(50), nullable=False)
    
    start_time = Column(DateTime, nullable=False)
    end_time = Column(DateTime, nullable=False)
    duration_minutes = Column(Integer, nullable=False)
    
    block_nature = Column(String(50), nullable=False, default="SINGLE_DEPARTMENT")
    primary_department = Column(String(50), nullable=False)
    
    power_block_active = Column(Boolean, default=False)
    traffic_block_active = Column(Boolean, default=True)
    st_disconnection_active = Column(Boolean, default=False)
    
    machinery_deployed = Column(JSON, default=list)
    caution_speed_kmph = Column(Integer, nullable=True)
    tsr_duration_hours = Column(Integer, nullable=True)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    plan = relationship("BlockPlan", back_populates="assignments")
    block_window = relationship("BlockWindow", back_populates="assignments")
    section = relationship("RailwaySection", back_populates="assignments")
    tasks = relationship("MaintenanceTask", secondary=plan_assignment_tasks, back_populates="assignments")
    messages = relationship("Message", back_populates="assignment")


class Message(Base):
    __tablename__ = "messages"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    sender_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    department = Column(String(50), nullable=False, index=True)
    plan_id = Column(String(36), ForeignKey("block_plans.id", ondelete="SET NULL"), nullable=True, index=True)
    assignment_id = Column(String(36), ForeignKey("plan_assignments.id", ondelete="SET NULL"), nullable=True)
    message_text = Column(Text, nullable=False)
    read_status = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    sender = relationship("User", back_populates="sent_messages")
    plan = relationship("BlockPlan", back_populates="messages")
    assignment = relationship("PlanAssignment", back_populates="messages")


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    title = Column(String(255), nullable=False)
    body = Column(Text, nullable=False)
    notification_type = Column(String(50), default="PLAN_UPDATE")
    entity_type = Column(String(50), nullable=True)
    entity_id = Column(String(36), nullable=True)
    is_read = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="notifications")


class OptimizationRun(Base):
    __tablename__ = "optimization_runs"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    run_code = Column(String(50), unique=True, nullable=False, index=True)
    plan_id = Column(String(36), ForeignKey("block_plans.id", ondelete="SET NULL"), nullable=True)
    initiated_by = Column(String(36), ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    status = Column(String(50), nullable=False, default="COMPLETED", index=True)
    
    input_task_count = Column(Integer, default=0)
    scheduled_task_count = Column(Integer, default=0)
    unscheduled_task_count = Column(Integer, default=0)
    
    solve_time_seconds = Column(Float, default=0.0)
    solver_status = Column(String(50), default="OPTIMAL")
    solver_log = Column(Text, nullable=True)
    objective_score = Column(Float, nullable=True)
    
    metrics_summary = Column(JSON, default=dict)
    solver_config = Column(JSON, default=dict)
    
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    plan = relationship("BlockPlan", back_populates="optimization_runs")
