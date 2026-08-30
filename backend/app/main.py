"""
COMPASS — Coordinated Optimal Maintenance Planning & Automated Scheduling System
FastAPI Backend Application
SIH 2026 Problem Statement 26027
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from typing import List, Dict, Optional, Any
from pydantic import BaseModel

from contextlib import asynccontextmanager
from .models.schemas import (
    Station, TrackSection, TrainSchedule, MaintenanceRequest,
    OptimizationResult, OptimizationConfig, ScheduledBlock
)
from .data.synthetic_corridor import (
    get_synthetic_stations, get_synthetic_sections,
    get_synthetic_trains, get_synthetic_maintenance_requests
)
from .engine.optimizer import BlockOptimizer
from .engine.metrics import MetricsAnalyzer
from .database.seed import seed_database, init_db


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize and seed database tables on startup
    try:
        init_db()
        seed_database()
    except Exception as e:
        print(f"Warning: Database initialization notice: {e}")
    yield


app = FastAPI(
    title="COMPASS Engine API",
    description="AI-Powered Automatic Block Planning to Maximize Asset Availability on Indian Railways",
    version="1.0.0",
    lifespan=lifespan
)

# Enable CORS for Next.js frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# In-memory working state
WORKING_STATE = {
    "stations": get_synthetic_stations(),
    "sections": get_synthetic_sections(),
    "trains": get_synthetic_trains(),
    "requests": get_synthetic_maintenance_requests(),
    "last_optimization_result": None
}


@app.get("/")
def read_root():
    return {
        "project": "COMPASS",
        "description": "Coordinated Optimal Maintenance Planning & Automated Scheduling System for Indian Railways",
        "status": "ONLINE",
        "version": "1.0.0",
        "mode": "PROTOTYPE (Synthetic Indian Railways Dataset - GZB-ALJN Section)"
    }


@app.get("/api/health")
def health_check():
    """Returns basic health-check status for COMPASS backend service."""
    from .database.session import test_db_connection
    db_conn = test_db_connection()
    return {
        "status": "healthy",
        "service": "compass-backend",
        "version": "1.0.0",
        "database": db_conn["status"],
        "optimizer": "Google OR-Tools CP-SAT Ready",
        "active_corridor": "GZB-ALJN HDN-1 (Synthetic)"
    }


@app.get("/api/database/status")
def get_database_status():
    """Returns detailed PostgreSQL/Supabase database tables and record counts."""
    from .database.session import test_db_connection, SessionLocal
    from .database.models import (
        User, RailwaySection, MaintenanceTask, BlockWindow,
        BlockPlan, PlanAssignment, Message, Notification, OptimizationRun
    )
    conn_info = test_db_connection()
    db = SessionLocal()
    try:
        counts = {
            "users": db.query(User).count(),
            "railway_sections": db.query(RailwaySection).count(),
            "maintenance_tasks": db.query(MaintenanceTask).count(),
            "block_windows": db.query(BlockWindow).count(),
            "block_plans": db.query(BlockPlan).count(),
            "plan_assignments": db.query(PlanAssignment).count(),
            "messages": db.query(Message).count(),
            "notifications": db.query(Notification).count(),
            "optimization_runs": db.query(OptimizationRun).count(),
        }
        return {
            "connection": conn_info,
            "table_record_counts": counts,
            "status": "READY"
        }
    except Exception as e:
        return {
            "connection": conn_info,
            "error": str(e),
            "status": "INITIALIZING"
        }
    finally:
        db.close()


@app.post("/api/demo/seed")
def seed_full_demo_dataset():
    """Seeds full ~200 tasks, ~150 windows, and 22 sections into the database."""
    from .database.session import SessionLocal
    from .database.models import User, RailwaySection, MaintenanceTask, BlockWindow, BlockPlan, PlanAssignment
    from .database.synthetic_generator import DISCLAIMER_LABEL
    from scripts.load_demo_data import load_demo_data_into_db

    load_demo_data_into_db()
    db = SessionLocal()
    try:
        return {
            "message": "Full synthetic demo dataset seeded successfully.",
            "disclaimer": DISCLAIMER_LABEL,
            "counts": {
                "users": db.query(User).count(),
                "sections": db.query(RailwaySection).count(),
                "block_windows": db.query(BlockWindow).count(),
                "maintenance_tasks": db.query(MaintenanceTask).count(),
                "block_plans": db.query(BlockPlan).count(),
                "plan_assignments": db.query(PlanAssignment).count()
            }
        }
    finally:
        db.close()


@app.post("/api/demo/reset")
def reset_demo_database():
    """Resets database and re-seeds with the full synthetic demo dataset."""
    from .database.session import SessionLocal
    from .database.models import (
        User, RailwaySection, MaintenanceTask, BlockWindow,
        BlockPlan, PlanAssignment, Message, Notification, OptimizationRun
    )
    db = SessionLocal()
    try:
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
    finally:
        db.close()

    # Re-seed
    return seed_full_demo_dataset()


@app.get("/api/tasks")
def list_tasks_from_database(department: Optional[str] = None, priority_tier: Optional[str] = None):
    """Lists maintenance tasks from the database with optional department/tier filters."""
    from .database.session import SessionLocal
    from .database.models import MaintenanceTask
    from .database.synthetic_generator import DISCLAIMER_LABEL
    db = SessionLocal()
    try:
        query = db.query(MaintenanceTask)
        if department:
            query = query.filter(MaintenanceTask.department == department)
        if priority_tier:
            query = query.filter(MaintenanceTask.priority_tier == priority_tier)
        tasks = query.limit(200).all()
        return {
            "disclaimer": DISCLAIMER_LABEL,
            "total_fetched": len(tasks),
            "tasks": [
                {
                    "id": t.id,
                    "task_code": t.task_code,
                    "department": t.department,
                    "section_id": t.section_id,
                    "title": t.title,
                    "duration_minutes": t.duration_minutes,
                    "criticality": t.criticality,
                    "safety_risk": t.safety_risk,
                    "overdue_days": t.overdue_days,
                    "priority_score": t.priority_score,
                    "priority_tier": t.priority_tier,
                    "status": t.status,
                    "is_shadow_eligible": t.is_shadow_eligible
                }
                for t in tasks
            ]
        }
    finally:
        db.close()


@app.get("/api/corridor")
def get_corridor_data():
    """Returns complete topology: stations, sections, scheduled trains, and baseline requests."""
    return {
        "corridor_name": "Ghaziabad (GZB) — Khurja (KRJ) — Aligarh (ALJN) HDN-1 Trunk Corridor",
        "zone": "Northern / North Central Railway (Simulated)",
        "total_length_km": 106.0,
        "stations": WORKING_STATE["stations"],
        "sections": WORKING_STATE["sections"],
        "trains_count": len(WORKING_STATE["trains"]),
        "active_requests_count": len(WORKING_STATE["requests"]),
        "has_optimized_plan": WORKING_STATE["last_optimization_result"] is not None
    }


@app.get("/api/stations", response_model=List[Station])
def list_stations():
    return WORKING_STATE["stations"]


@app.get("/api/sections", response_model=List[TrackSection])
def list_sections():
    return WORKING_STATE["sections"]


@app.get("/api/trains", response_model=List[TrainSchedule])
def list_trains():
    return WORKING_STATE["trains"]


@app.get("/api/requests", response_model=List[MaintenanceRequest])
def list_maintenance_requests():
    return WORKING_STATE["requests"]


@app.post("/api/requests", response_model=MaintenanceRequest)
def create_maintenance_request(request: MaintenanceRequest):
    # Assign request_id if not present
    if not request.request_id:
        request.request_id = f"REQ_{request.department.value}_{len(WORKING_STATE['requests']) + 1:03d}"
    WORKING_STATE["requests"].append(request)
    return request


@app.post("/api/optimize", response_model=OptimizationResult)
def run_optimization(config: Optional[OptimizationConfig] = None):
    """
    Executes Google OR-Tools CP-SAT Block Optimization Solver.
    Bundles cross-departmental requests into joint shadow blocks while protecting train punctuality.
    """
    optimizer = BlockOptimizer(config=config)
    result = optimizer.optimize(
        requests=WORKING_STATE["requests"],
        trains=WORKING_STATE["trains"],
        sections=WORKING_STATE["sections"]
    )
    WORKING_STATE["last_optimization_result"] = result
    return result


@app.get("/api/metrics")
def get_comparative_metrics():
    """Returns Before/After comparative analytics and efficiency gains."""
    if not WORKING_STATE["last_optimization_result"]:
        # Run optimization if not yet executed
        optimizer = BlockOptimizer()
        WORKING_STATE["last_optimization_result"] = optimizer.optimize(
            requests=WORKING_STATE["requests"],
            trains=WORKING_STATE["trains"],
            sections=WORKING_STATE["sections"]
        )
        
    summary = MetricsAnalyzer.generate_comparative_summary(
        WORKING_STATE["last_optimization_result"],
        WORKING_STATE["trains"]
    )
    return summary


class DisruptionPayload(BaseModel):
    disruption_type: str  # "URGENT_RAIL_FRACTURE", "TRAIN_DELAY_OVERRUN", "OHE_BREAKDOWN"
    section_id: str
    track_type: str
    duration_min: int
    start_km: float
    end_km: float


@app.post("/api/simulate-disruption")
def simulate_disruption(payload: DisruptionPayload):
    """
    Simulates a real-time operational disruption (e.g. emergency rail fracture or OHE snag)
    and prepares state for instant What-If dynamic re-optimization.
    """
    # Create emergency request
    emergency_req = MaintenanceRequest(
        request_id=f"EMERGENCY_{payload.disruption_type[:6]}_{len(WORKING_STATE['requests']) + 1}",
        department="ENGINEERING" if "RAIL" in payload.disruption_type else "TRD",
        title=f"EMERGENCY: {payload.disruption_type.replace('_', ' ').title()}",
        asset_id=f"ASSET_EMERGENCY_{payload.section_id}",
        asset_name=f"Urgent Track Interlock {payload.section_id}",
        section_id=payload.section_id,
        track_type=payload.track_type, # type: ignore
        start_km=payload.start_km,
        end_km=payload.end_km,
        required_duration_min=payload.duration_min,
        min_duration_min=int(payload.duration_min * 0.8),
        earliest_start_min=60,
        latest_finish_min=360,
        urgency_level="EMERGENCY", # type: ignore
        degradation_score=100.0,
        calculated_priority=100.0,
        priority_reasoning="REAL-TIME DISRUPTION: Immediate traffic block demanded for safety.",
        requires_power_block="OHE" in payload.disruption_type,
        requires_traffic_block=True,
        requires_s_and_t_disconnection=False,
        is_shadow_eligible=False,
        machinery="Emergency Breakdown Van & Quick Response Team"
    )
    
    WORKING_STATE["requests"].insert(0, emergency_req)
    
    # Auto re-optimize
    optimizer = BlockOptimizer()
    new_result = optimizer.optimize(
        requests=WORKING_STATE["requests"],
        trains=WORKING_STATE["trains"],
        sections=WORKING_STATE["sections"]
    )
    WORKING_STATE["last_optimization_result"] = new_result
    
    return {
        "message": f"Real-time disruption '{payload.disruption_type}' injected successfully.",
        "emergency_request_id": emergency_req.request_id,
        "new_optimization_result": new_result
    }


@app.post("/api/reset")
def reset_demo_state():
    """Resets all working state back to clean synthetic defaults."""
    WORKING_STATE["stations"] = get_synthetic_stations()
    WORKING_STATE["sections"] = get_synthetic_sections()
    WORKING_STATE["trains"] = get_synthetic_trains()
    WORKING_STATE["requests"] = get_synthetic_maintenance_requests()
    WORKING_STATE["last_optimization_result"] = None
    return {"message": "COMPASS state reset to default synthetic corridor."}
