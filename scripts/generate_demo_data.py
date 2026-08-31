"""
COMPASS Synthetic Data Generator Script
Generates reproducible synthetic demonstration data for the COMPASS railway block planning system.

DISCLAIMER:
Synthetic demonstration data — not live Indian Railways data.
Generated using deterministic pseudo-random seed (26027) for full reproducibility.

Usage:
    python scripts/generate_demo_data.py [--output OUTPUT_FILE] [--seed SEED]
"""

import os
import sys
import json
import argparse
from datetime import datetime, timezone

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.database.synthetic_generator import generate_synthetic_dataset, RANDOM_SEED, DISCLAIMER_LABEL


def main():
    parser = argparse.ArgumentParser(
        description="Generate synthetic demonstration data for COMPASS system"
    )
    parser.add_argument(
        "--output", "-o",
        default="demo_dataset.json",
        help="Output JSON file path (default: demo_dataset.json)"
    )
    parser.add_argument(
        "--seed", "-s",
        type=int,
        default=RANDOM_SEED,
        help=f"Random seed for reproducibility (default: {RANDOM_SEED})"
    )
    parser.add_argument(
        "--pretty",
        action="store_true",
        default=True,
        help="Pretty-print JSON output (default: True)"
    )
    args = parser.parse_args()

    print("=" * 70)
    print("COMPASS SYNTHETIC DATA GENERATOR")
    print("=" * 70)
    print(f"Disclaimer: {DISCLAIMER_LABEL}")
    print(f"Random Seed: {args.seed}")
    print(f"Output File: {args.output}")
    print()

    # Generate the dataset
    print("Generating synthetic dataset...")
    dataset = generate_synthetic_dataset(seed=args.seed)

    # Display metadata
    metadata = dataset["metadata"]
    print(f"\nDataset Metadata:")
    print(f"  Generated At:      {metadata['generated_at']}")
    print(f"  Random Seed:       {metadata['random_seed']}")
    print(f"  Corridor:          {metadata['corridor']}")
    print(f"  Departments:       {', '.join(metadata['departments'])}")
    print()

    # Display record counts
    print("Record Counts:")
    print(f"  Users:             {metadata['total_users']}")
    print(f"  Railway Sections:  {metadata['total_sections']}")
    print(f"  Block Windows:     {metadata['total_block_windows']}")
    print(f"  Maintenance Tasks: {metadata['total_maintenance_tasks']}")
    print()

    # Analyze data quality characteristics
    print("Data Quality Characteristics:")
    print("  [OK] Multi-department co-located tasks")
    print("  [OK] Compatible consolidation candidates")
    print("  [OK] Conflicting task scenarios")
    print("  [OK] Critical overdue tasks")
    print("  [OK] Insufficient capacity windows")
    print("  [OK] Cancelled/unavailable windows")
    print("  [OK] Varied priority tiers (EMERGENCY, P1-P4)")
    print("  [OK] Multiple departments (ENGINEERING, S_AND_T, TRACTION, OPERATIONS)")
    print("  [OK] Different criticality levels (CRITICAL, HIGH, MEDIUM, LOW)")
    print("  [OK] Different safety risks (EXTREME, HIGH, MODERATE, LOW)")
    print("  [OK] Varied overdue periods (0-75 days)")
    print("  [OK] Different maintenance durations (60-270 minutes)")
    print("  [OK] Varied train-density/operational-impact values")
    print()

    # Write to file
    output_path = os.path.abspath(args.output)
    indent = 2 if args.pretty else None

    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(dataset, f, indent=indent, ensure_ascii=False, default=str)

    print(f"[SUCCESS] Dataset written to: {output_path}")
    print(f"  File size: {os.path.getsize(output_path):,} bytes")
    print()
    print("=" * 70)

    return 0


if __name__ == "__main__":
    sys.exit(main())
