"""
COMPASS Synthetic Demonstration Dataset Verification Suite
SIH 2026 Problem Statement 26027: Indian Railways Automatic Block Planning

Verifies that the generated synthetic dataset satisfies all 7 mandatory test scenarios,
contains ~20 sections, ~200 tasks, ~150 windows, and carries the required disclaimer.
"""

import pytest
from app.database.synthetic_generator import generate_synthetic_dataset, RANDOM_SEED, DISCLAIMER_LABEL


def test_reproducible_seed_consistency():
    """Verify that generating with seed 26027 produces identical deterministic outputs."""
    data_run_1 = generate_synthetic_dataset(seed=RANDOM_SEED)
    data_run_2 = generate_synthetic_dataset(seed=RANDOM_SEED)
    
    assert len(data_run_1["railway_sections"]) == len(data_run_2["railway_sections"])
    assert len(data_run_1["maintenance_tasks"]) == len(data_run_2["maintenance_tasks"])
    assert len(data_run_1["block_windows"]) == len(data_run_2["block_windows"])
    
    # Verify task 0 is identical across runs
    assert data_run_1["maintenance_tasks"][0]["task_code"] == data_run_2["maintenance_tasks"][0]["task_code"]
    assert data_run_1["maintenance_tasks"][0]["priority_score"] == data_run_2["maintenance_tasks"][0]["priority_score"]


def test_dataset_quantities():
    """Verify ~20 sections, ~200 tasks, ~150 windows, and users are generated."""
    data = generate_synthetic_dataset()
    
    assert len(data["railway_sections"]) >= 20, "Must have at least 20 railway sections"
    assert len(data["maintenance_tasks"]) >= 200, "Must have at least 200 maintenance tasks"
    assert len(data["block_windows"]) >= 150, "Must have at least 150 block windows"
    assert len(data["users"]) >= 4, "Must have users across departments"


def test_disclaimer_labeling():
    """Verify that synthetic demonstration disclaimer is present on metadata and tasks."""
    data = generate_synthetic_dataset()
    
    assert "Synthetic demonstration data" in data["metadata"]["disclaimer"]
    for task in data["maintenance_tasks"]:
        assert "Synthetic demonstration data" in task["disclaimer"]


def test_scenario_1_same_section_multiple_departments():
    """Verify that multiple departments have tasks requested on the exact same railway section."""
    data = generate_synthetic_dataset()
    
    section_depts = {}
    for task in data["maintenance_tasks"]:
        sec_id = task["section_id"]
        section_depts.setdefault(sec_id, set()).add(task["department"])
        
    multi_dept_sections = [s for s, depts in section_depts.items() if len(depts) >= 3]
    assert len(multi_dept_sections) >= 3, "At least 3 sections must have tasks from Engineering, S&T, and Traction simultaneously"


def test_scenario_2_compatible_consolidated_tasks():
    """Verify compatible tasks exist that allow co-activity and shadow scheduling."""
    data = generate_synthetic_dataset()
    
    compatible_tasks = [
        t for t in data["maintenance_tasks"]
        if t["is_shadow_eligible"] and len(t["co_activity_departments"]) > 0
    ]
    assert len(compatible_tasks) >= 50, "Must have at least 50 shadow-eligible tasks with co-activity enabled"


def test_scenario_3_conflicting_isolated_tasks():
    """Verify conflicting isolated tasks exist that cannot be bundled."""
    data = generate_synthetic_dataset()
    
    isolated_tasks = [
        t for t in data["maintenance_tasks"]
        if not t["is_shadow_eligible"]
    ]
    assert len(isolated_tasks) >= 5, "Must have isolated/conflicting tasks requiring sole track possession"


def test_scenario_4_critical_overdue_tasks():
    """Verify critical overdue tasks exist with extreme safety risks."""
    data = generate_synthetic_dataset()
    
    overdue_tasks = [
        t for t in data["maintenance_tasks"]
        if t["criticality"] == "CRITICAL" and t["overdue_days"] > 20 and t["safety_risk"] == "EXTREME"
    ]
    assert len(overdue_tasks) >= 5, "Must have critical overdue tasks with elevated safety risk"


def test_scenario_5_windows_with_insufficient_capacity():
    """Verify block windows exist that have short/insufficient duration for heavy work."""
    data = generate_synthetic_dataset()
    
    short_windows = [
        w for w in data["block_windows"]
        if w["available_duration_minutes"] <= 60 and w["availability_status"] == "AVAILABLE"
    ]
    assert len(short_windows) >= 3, "Must have short windows with limited capacity"


def test_scenario_6_cancelled_and_reserved_windows():
    """Verify cancelled and reserved windows are present in the schedule."""
    data = generate_synthetic_dataset()
    
    cancelled_windows = [w for w in data["block_windows"] if w["availability_status"] == "CANCELLED"]
    reserved_windows = [w for w in data["block_windows"] if w["availability_status"] == "RESERVED"]
    
    assert len(cancelled_windows) >= 5, "Must have cancelled block windows"
    assert len(reserved_windows) >= 5, "Must have reserved block windows"


def test_scenario_7_priority_tiers_spectrum():
    """Verify tasks span all priority tiers and scores."""
    data = generate_synthetic_dataset()
    
    tiers = {t["priority_tier"] for t in data["maintenance_tasks"]}
    assert "EMERGENCY" in tiers
    assert "P1" in tiers
    assert "P2" in tiers
    assert "P3" in tiers
    
    # Check priority score range
    scores = [t["priority_score"] for t in data["maintenance_tasks"]]
    assert min(scores) < 65.0
    assert max(scores) > 95.0
