"""
COMPASS Unit & Integration Test Suite
Verifies CP-SAT solver constraint satisfaction, cross-department block consolidation, and API integrity.
"""

import pytest
from fastapi.testclient import TestClient

from app.models.schemas import (
    MaintenanceRequest, TrainSchedule, TrackSection, OptimizationConfig,
    Department, TrackType, UrgencyLevel
)
from app.data.synthetic_corridor import (
    get_synthetic_stations, get_synthetic_sections,
    get_synthetic_trains, get_synthetic_maintenance_requests
)
from app.engine.optimizer import BlockOptimizer
from app.engine.metrics import MetricsAnalyzer
from app.main import app


client = TestClient(app)


def test_synthetic_data_integrity():
    """Verify synthetic dataset covers stations, sections, trains, and requests."""
    stations = get_synthetic_stations()
    sections = get_synthetic_sections()
    trains = get_synthetic_trains()
    requests = get_synthetic_maintenance_requests()
    
    assert len(stations) >= 10, "Corridor must have at least 10 stations"
    assert len(sections) >= 20, "Corridor must have UP, DOWN and 3rd line sections"
    assert len(trains) >= 15, "Timetable must have high-density train operations"
    assert len(requests) >= 8, "Must have multi-department maintenance requests"
    assert stations[0].code == "GZB"
    assert stations[-1].code == "ALJN"


def test_optimizer_execution():
    """Verify CP-SAT optimizer generates an optimal or feasible schedule."""
    sections = get_synthetic_sections()
    trains = get_synthetic_trains()
    requests = get_synthetic_maintenance_requests()
    
    optimizer = BlockOptimizer()
    result = optimizer.optimize(requests, trains, sections)
    
    assert result.status in ["OPTIMAL", "FEASIBLE"]
    assert len(result.scheduled_blocks) > 0
    assert result.metrics.scheduled_requests > 0
    assert result.metrics.fulfillment_rate_pct >= 70.0


def test_cross_departmental_joint_bundling():
    """Verify that co-located requests from different departments are bundled into JOINT blocks."""
    sections = get_synthetic_sections()
    trains = get_synthetic_trains()
    requests = get_synthetic_maintenance_requests()
    
    optimizer = BlockOptimizer()
    result = optimizer.optimize(requests, trains, sections)
    
    joint_blocks = [b for b in result.scheduled_blocks if b.block_nature == "JOINT_COORDINATED"]
    assert len(joint_blocks) >= 1, "At least one joint block should be formed by shadow bundling"
    
    for jb in joint_blocks:
        assert len(jb.consolidated_requests) >= 2
        depts = {r.department for r in jb.consolidated_requests}
        assert len(depts) >= 2, "Joint block must contain at least 2 distinct departments"


def test_no_block_train_direct_overlap():
    """Verify that trains and traffic blocks on the same section do not collide without delay/rerouting."""
    sections = get_synthetic_sections()
    trains = get_synthetic_trains()
    requests = get_synthetic_maintenance_requests()
    
    optimizer = BlockOptimizer()
    result = optimizer.optimize(requests, trains, sections)
    
    affected_map = {t.train_no: t for t in result.affected_trains}
    
    for block in result.scheduled_blocks:
        if not block.traffic_block_active:
            continue
            
        for tr in trains:
            if block.section_id in tr.scheduled_section_times:
                aff = affected_map.get(tr.train_no)
                delay = aff.delay_min if aff else 0
                is_diverted = (aff is not None and aff.rerouted_track is not None)
                
                # If train was diverted via 3rd line chord, it safely bypasses the blocked track
                if is_diverted:
                    continue
                    
                t_sched = tr.scheduled_section_times[block.section_id]
                actual_entry = t_sched["entry"] + delay
                actual_exit = t_sched["exit"] + delay
                
                # Verify train either completes before block starts OR enters after block ends
                is_valid = (actual_exit <= block.start_time_min) or (actual_entry >= block.end_time_min)
                assert is_valid, (
                    f"Conflict detected: Train {tr.train_no} [{actual_entry}, {actual_exit}] "
                    f"overlaps with Block {block.block_id} [{block.start_time_min}, {block.end_time_min}] "
                    f"on section {block.section_id}"
                )


def test_metrics_analyzer():
    """Verify Before/After metrics computation and efficiency gains."""
    sections = get_synthetic_sections()
    trains = get_synthetic_trains()
    requests = get_synthetic_maintenance_requests()
    
    optimizer = BlockOptimizer()
    result = optimizer.optimize(requests, trains, sections)
    
    summary = MetricsAnalyzer.generate_comparative_summary(result, trains)
    assert "kpi_overview" in summary
    assert "before_vs_after" in summary
    assert summary["before_vs_after"]["improvement"]["line_capacity_saved_hours"] >= 0


def test_api_endpoints():
    """Verify FastAPI Phase 4 endpoints return valid 200 responses."""
    # Root
    res = client.get("/")
    assert res.status_code == 200
    assert res.json()["project"] == "COMPASS"

    # Health check (Phase 1)
    res = client.get("/api/health")
    assert res.status_code == 200
    health_data = res.json()
    assert health_data["status"] == "healthy"

    # Sections (Phase 4)
    res = client.get("/api/sections")
    assert res.status_code == 200
    sections_data = res.json()
    assert "sections" in sections_data
    assert "total" in sections_data

    # Tasks with filtering (Phase 4)
    res = client.get("/api/tasks")
    assert res.status_code == 200
    tasks_data = res.json()
    assert "tasks" in tasks_data
    assert "total" in tasks_data

    # Tasks with filters
    res = client.get("/api/tasks?department=ENGINEERING&priority_tier=P1")
    assert res.status_code == 200

    # Block windows (Phase 4)
    res = client.get("/api/windows")
    assert res.status_code == 200
    windows_data = res.json()
    assert "windows" in windows_data
    assert "total" in windows_data

    # Plans (Phase 4)
    res = client.get("/api/plans")
    assert res.status_code == 200
    plans_data = res.json()
    assert "plans" in plans_data

    # Messages (Phase 4)
    res = client.get("/api/messages")
    assert res.status_code == 200
    messages_data = res.json()
    assert "messages" in messages_data

    # Notifications (Phase 4)
    res = client.get("/api/notifications")
    assert res.status_code == 200
    notifications_data = res.json()
    assert "notifications" in notifications_data

    # Optimizer endpoint exists (Phase 4)
    res = client.get("/api/optimizer/status")
    assert res.status_code == 200
    opt_status = res.json()
    assert opt_status["status"] == "ready"
    assert opt_status["solver"] == "Google OR-Tools CP-SAT"
