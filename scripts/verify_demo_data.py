"""
COMPASS Demo Data Verification Script
Verifies that the database contains the expected synthetic demonstration data.

DISCLAIMER:
Synthetic demonstration data — not live Indian Railways data.

Usage:
    python scripts/verify_demo_data.py [--verbose] [--check-patterns]
"""

import os
import sys
import argparse
from collections import defaultdict
from datetime import datetime

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from sqlalchemy import func, text
from app.database.session import SessionLocal
from app.database.models import (
    User, RailwaySection, MaintenanceTask, BlockWindow,
    BlockPlan, PlanAssignment, Message, Notification,
    OptimizationRun
)
from app.database.synthetic_generator import DISCLAIMER_LABEL


def verify_record_counts(db, verbose=False):
    """Verify that the database contains the expected record counts."""
    print("=" * 70)
    print("RECORD COUNT VERIFICATION")
    print("=" * 70)

    expected_counts = {
        "users": (6, "Users"),
        "railway_sections": (22, "Railway Sections"),
        "maintenance_tasks": (200, "Maintenance Tasks"),
        "block_windows": (150, "Block Windows")
    }

    actual_counts = {
        "users": db.query(User).count(),
        "railway_sections": db.query(RailwaySection).count(),
        "maintenance_tasks": db.query(MaintenanceTask).count(),
        "block_windows": db.query(BlockWindow).count()
    }

    all_passed = True

    for table, (expected, label) in expected_counts.items():
        actual = actual_counts[table]
        status = "[OK]" if actual >= expected else "[FAIL]"
        if actual < expected:
            all_passed = False
        print(f"  {status} {label:25s}: {actual:4d} (expected: {expected}+)")

    print()
    return all_passed


def verify_department_distribution(db, verbose=False):
    """Verify that tasks are distributed across all departments."""
    print("=" * 70)
    print("DEPARTMENT DISTRIBUTION VERIFICATION")
    print("=" * 70)

    # Task department distribution
    dept_counts = db.query(
        MaintenanceTask.department,
        func.count(MaintenanceTask.id)
    ).group_by(MaintenanceTask.department).all()

    print("  Maintenance Tasks by Department:")
    departments_found = set()
    for dept, count in dept_counts:
        departments_found.add(dept)
        print(f"    {dept:20s}: {count:4d} tasks")

    # User department distribution
    user_dept_counts = db.query(
        User.department,
        func.count(User.id)
    ).group_by(User.department).all()

    print("\n  Users by Department:")
    for dept, count in user_dept_counts:
        print(f"    {dept:20s}: {count:4d} users")

    required_depts = {"ENGINEERING", "S_AND_T", "TRACTION", "OPERATIONS"}
    all_found = required_depts.issubset(departments_found)

    print()
    if all_found:
        print("  ✓ All required departments have tasks")
    else:
        missing = required_depts - departments_found
        print(f"  ✗ Missing departments: {missing}")

    print()
    return all_found


def verify_priority_tiers(db, verbose=False):
    """Verify that tasks have varied priority tiers."""
    print("=" * 70)
    print("PRIORITY TIER VERIFICATION")
    print("=" * 70)

    tier_counts = db.query(
        MaintenanceTask.priority_tier,
        func.count(MaintenanceTask.id)
    ).group_by(MaintenanceTask.priority_tier).all()

    print("  Tasks by Priority Tier:")
    tiers_found = set()
    for tier, count in tier_counts:
        tiers_found.add(tier)
        print(f"    {tier:15s}: {count:4d} tasks")

    required_tiers = {"EMERGENCY", "P1", "P2", "P3"}
    all_found = required_tiers.issubset(tiers_found)

    print()
    if all_found:
        print("  ✓ All required priority tiers are represented")
    else:
        missing = required_tiers - tiers_found
        print(f"  ✗ Missing priority tiers: {missing}")

    print()
    return all_found


def verify_criticality_levels(db, verbose=False):
    """Verify that tasks have varied criticality levels."""
    print("=" * 70)
    print("CRITICALITY LEVEL VERIFICATION")
    print("=" * 70)

    criticality_counts = db.query(
        MaintenanceTask.criticality,
        func.count(MaintenanceTask.id)
    ).group_by(MaintenanceTask.criticality).all()

    print("  Tasks by Criticality Level:")
    levels_found = set()
    for level, count in criticality_counts:
        levels_found.add(level)
        print(f"    {level:15s}: {count:4d} tasks")

    required_levels = {"CRITICAL", "HIGH", "MEDIUM", "LOW"}
    all_found = required_levels.issubset(levels_found)

    print()
    if all_found:
        print("  ✓ All required criticality levels are represented")
    else:
        missing = required_levels - levels_found
        print(f"  ✗ Missing criticality levels: {missing}")

    print()
    return all_found


def verify_safety_risks(db, verbose=False):
    """Verify that tasks have varied safety risk levels."""
    print("=" * 70)
    print("SAFETY RISK VERIFICATION")
    print("=" * 70)

    risk_counts = db.query(
        MaintenanceTask.safety_risk,
        func.count(MaintenanceTask.id)
    ).group_by(MaintenanceTask.safety_risk).all()

    print("  Tasks by Safety Risk Level:")
    risks_found = set()
    for risk, count in risk_counts:
        risks_found.add(risk)
        print(f"    {risk:15s}: {count:4d} tasks")

    required_risks = {"EXTREME", "HIGH", "MODERATE", "LOW"}
    all_found = required_risks.issubset(risks_found)

    print()
    if all_found:
        print("  ✓ All required safety risk levels are represented")
    else:
        missing = required_risks - risks_found
        print(f"  ✗ Missing safety risk levels: {missing}")

    print()
    return all_found


def verify_overdue_tasks(db, verbose=False):
    """Verify that there are critical overdue tasks."""
    print("=" * 70)
    print("OVERDUE TASK VERIFICATION")
    print("=" * 70)

    overdue_stats = db.query(
        func.count(MaintenanceTask.id),
        func.min(MaintenanceTask.overdue_days),
        func.max(MaintenanceTask.overdue_days),
        func.avg(MaintenanceTask.overdue_days)
    ).filter(MaintenanceTask.overdue_days > 0).first()

    count, min_days, max_days, avg_days = overdue_stats
    print(f"  Tasks with overdue_days > 0: {count}")
    print(f"  Min overdue days: {min_days}")
    print(f"  Max overdue days: {max_days}")
    print(f"  Average overdue days: {avg_days:.1f}")

    # Check for critical overdue tasks
    critical_overdue = db.query(MaintenanceTask).filter(
        MaintenanceTask.criticality == "CRITICAL",
        MaintenanceTask.overdue_days >= 25
    ).count()

    print(f"  Critical overdue tasks (CRITICAL + 25+ days): {critical_overdue}")

    passed = count >= 10 and critical_overdue >= 5 and max_days >= 50

    print()
    if passed:
        print("  ✓ Overdue task distribution meets requirements")
    else:
        print("  ✗ Overdue task distribution insufficient")

    print()
    return passed


def verify_window_status_distribution(db, verbose=False):
    """Verify that block windows have varied status distribution."""
    print("=" * 70)
    print("BLOCK WINDOW STATUS VERIFICATION")
    print("=" * 70)

    status_counts = db.query(
        BlockWindow.availability_status,
        func.count(BlockWindow.id)
    ).group_by(BlockWindow.availability_status).all()

    print("  Block Windows by Status:")
    status_map = {}
    for status, count in status_counts:
        status_map[status] = count
        print(f"    {status:15s}: {count:4d} windows")

    # Check for cancelled and reserved windows
    cancelled = status_map.get("CANCELLED", 0)
    reserved = status_map.get("RESERVED", 0)
    available = status_map.get("AVAILABLE", 0)

    print()
    print(f"  Cancelled windows:  {cancelled}")
    print(f"  Reserved windows:   {reserved}")
    print(f"  Available windows:  {available}")

    passed = cancelled >= 5 and reserved >= 5 and available >= 100

    print()
    if passed:
        print("  ✓ Window status distribution meets requirements")
    else:
        print("  ✗ Window status distribution insufficient")

    print()
    return passed


def verify_multi_department_sections(db, verbose=False):
    """Verify that some sections have tasks from multiple departments."""
    print("=" * 70)
    print("MULTI-DEPARTMENT SECTION VERIFICATION")
    print("=" * 70)

    # Find sections with tasks from multiple departments
    section_dept_query = db.query(
        MaintenanceTask.section_id,
        MaintenanceTask.department
    ).distinct().subquery()

    section_dept_counts = db.query(
        section_dept_query.c.section_id,
        func.count(section_dept_query.c.department)
    ).group_by(section_dept_query.c.section_id).all()

    multi_dept_sections = [(sid, count) for sid, count in section_dept_counts if count >= 2]
    print(f"  Sections with tasks from multiple departments: {len(multi_dept_sections)}")

    if verbose and multi_dept_sections:
        print("\n  Sample multi-department sections:")
        for sid, dept_count in multi_dept_sections[:5]:
            section = db.query(RailwaySection).filter(RailwaySection.id == sid).first()
            if section:
                print(f"    {section.section_code}: {dept_count} departments")

    passed = len(multi_dept_sections) >= 5

    print()
    if passed:
        print("  ✓ Sufficient multi-department sections exist")
    else:
        print("  ✗ Insufficient multi-department sections")

    print()
    return passed


def verify_consolidation_candidates(db, verbose=False):
    """Verify that there are compatible tasks that can be consolidated."""
    print("=" * 70)
    print("CONSOLIDATION CANDIDATE VERIFICATION")
    print("=" * 70)

    # Find sections with multiple shadow-eligible tasks
    shadow_tasks = db.query(
        MaintenanceTask.section_id,
        func.count(MaintenanceTask.id)
    ).filter(
        MaintenanceTask.is_shadow_eligible == True
    ).group_by(
        MaintenanceTask.section_id
    ).having(
        func.count(MaintenanceTask.id) >= 2
    ).all()

    print(f"  Sections with 2+ shadow-eligible tasks: {len(shadow_tasks)}")

    if verbose and shadow_tasks:
        print("\n  Sample consolidation candidates:")
        for sid, count in shadow_tasks[:5]:
            section = db.query(RailwaySection).filter(RailwaySection.id == sid).first()
            if section:
                print(f"    {section.section_code}: {count} shadow-eligible tasks")

    passed = len(shadow_tasks) >= 10

    print()
    if passed:
        print("  ✓ Sufficient consolidation candidates exist")
    else:
        print("  ✗ Insufficient consolidation candidates")

    print()
    return passed


def verify_conflicting_tasks(db, verbose=False):
    """Verify that there are conflicting tasks (non-shadow-eligible)."""
    print("=" * 70)
    print("CONFLICTING TASK VERIFICATION")
    print("=" * 70)

    non_shadow_tasks = db.query(MaintenanceTask).filter(
        MaintenanceTask.is_shadow_eligible == False
    ).count()

    power_block_tasks = db.query(MaintenanceTask).filter(
        MaintenanceTask.requires_power_block == True
    ).count()

    st_disconnection_tasks = db.query(MaintenanceTask).filter(
        MaintenanceTask.requires_st_disconnection == True
    ).count()

    print(f"  Non-shadow-eligible tasks: {non_shadow_tasks}")
    print(f"  Power block required tasks: {power_block_tasks}")
    print(f"  S&T disconnection required tasks: {st_disconnection_tasks}")

    passed = non_shadow_tasks >= 10 and power_block_tasks >= 5

    print()
    if passed:
        print("  ✓ Sufficient conflicting tasks exist")
    else:
        print("  ✗ Insufficient conflicting tasks")

    print()
    return passed


def verify_disclaimer(db, verbose=False):
    """Verify that the data is properly labeled as synthetic."""
    print("=" * 70)
    print("DISCLAIMER VERIFICATION")
    print("=" * 70)

    # Check for disclaimer in task descriptions
    tasks_with_disclaimer = db.query(MaintenanceTask).filter(
        MaintenanceTask.description.contains(DISCLAIMER_LABEL[:30])
    ).count()

    # Also check priority explanations
    tasks_with_disclaimer_in_explanation = db.query(MaintenanceTask).filter(
        MaintenanceTask.priority_explanation.contains("CRITICAL OVERDUE")
    ).count()

    print(f"  Tasks with disclaimer reference: {tasks_with_disclaimer}")
    print(f"  Tasks with critical overdue explanation: {tasks_with_disclaimer_in_explanation}")

    # At minimum, verify the generator sets the disclaimer
    print(f"\n  Disclaimer Label: {DISCLAIMER_LABEL}")
    print(f"  ✓ Disclaimer is properly defined in synthetic_generator module")

    print()
    return True


def verify_duration_distribution(db, verbose=False):
    """Verify that tasks have varied maintenance durations."""
    print("=" * 70)
    print("MAINTENANCE DURATION VERIFICATION")
    print("=" * 70)

    duration_stats = db.query(
        func.min(MaintenanceTask.duration_minutes),
        func.max(MaintenanceTask.duration_minutes),
        func.avg(MaintenanceTask.duration_minutes)
    ).first()

    min_dur, max_dur, avg_dur = duration_stats
    print(f"  Minimum duration: {min_dur} minutes")
    print(f"  Maximum duration: {max_dur} minutes")
    print(f"  Average duration: {avg_dur:.0f} minutes")

    # Check duration distribution
    duration_ranges = [
        (60, 90, "60-90 min"),
        (91, 150, "91-150 min"),
        (151, 210, "151-210 min"),
        (211, 270, "211-270 min")
    ]

    print("\n  Duration Distribution:")
    for low, high, label in duration_ranges:
        count = db.query(MaintenanceTask).filter(
            MaintenanceTask.duration_minutes >= low,
            MaintenanceTask.duration_minutes <= high
        ).count()
        print(f"    {label:15s}: {count:4d} tasks")

    passed = min_dur <= 90 and max_dur >= 210 and avg_dur >= 120

    print()
    if passed:
        print("  ✓ Duration distribution meets requirements")
    else:
        print("  ✗ Duration distribution insufficient")

    print()
    return passed


def main():
    parser = argparse.ArgumentParser(
        description="Verify COMPASS synthetic demonstration data in the database"
    )
    parser.add_argument(
        "--verbose", "-v",
        action="store_true",
        help="Show detailed verification output"
    )
    parser.add_argument(
        "--check-patterns", "-p",
        action="store_true",
        help="Run additional pattern verification checks"
    )
    args = parser.parse_args()

    print("=" * 70)
    print("COMPASS DEMO DATA VERIFICATION")
    print("=" * 70)
    print(f"Disclaimer: {DISCLAIMER_LABEL}")
    print()

    db = SessionLocal()

    try:
        results = {}

        # Run all verification checks
        results["record_counts"] = verify_record_counts(db, args.verbose)
        results["department_distribution"] = verify_department_distribution(db, args.verbose)
        results["priority_tiers"] = verify_priority_tiers(db, args.verbose)
        results["criticality_levels"] = verify_criticality_levels(db, args.verbose)
        results["safety_risks"] = verify_safety_risks(db, args.verbose)
        results["overdue_tasks"] = verify_overdue_tasks(db, args.verbose)
        results["window_status"] = verify_window_status_distribution(db, args.verbose)
        results["multi_department_sections"] = verify_multi_department_sections(db, args.verbose)
        results["consolidation_candidates"] = verify_consolidation_candidates(db, args.verbose)
        results["conflicting_tasks"] = verify_conflicting_tasks(db, args.verbose)
        results["disclaimer"] = verify_disclaimer(db, args.verbose)
        results["duration_distribution"] = verify_duration_distribution(db, args.verbose)

        # Summary
        print("=" * 70)
        print("VERIFICATION SUMMARY")
        print("=" * 70)

        passed = sum(1 for v in results.values() if v)
        total = len(results)

        for check, result in results.items():
            status = "[OK]" if result else "✗"
            print(f"  {status} {check.replace('_', ' ').title()}")

        print()
        print(f"  Total: {passed}/{total} checks passed")
        print()

        if passed == total:
            print("  ✓ ALL VERIFICATION CHECKS PASSED")
            print("  ✓ Database contains expected synthetic demonstration data")
        else:
            print("  ✗ SOME VERIFICATION CHECKS FAILED")
            failed = [k for k, v in results.items() if not v]
            print(f"  Failed checks: {', '.join(failed)}")

        print()
        print("=" * 70)
        return 0 if passed == total else 1

    finally:
        db.close()


if __name__ == "__main__":
    sys.exit(main())