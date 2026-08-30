"""
COMPASS Dataset Generator & Exporter
SIH 2026 Problem Statement 26027: Indian Railways Automatic Block Planning

Exports synthetic demonstration data to JSON and CSV formats.
"""

import os
import sys
import json
import csv

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.database.synthetic_generator import generate_synthetic_dataset, DISCLAIMER_LABEL


def export_datasets():
    datasets_dir = os.path.dirname(__file__)
    os.makedirs(datasets_dir, exist_ok=True)
    
    print("Generating reproducible synthetic dataset (Seed: 26027)...")
    data = generate_synthetic_dataset()
    
    # 1. Complete Dataset JSON
    full_json_path = os.path.join(datasets_dir, "complete_synthetic_dataset.json")
    with open(full_json_path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)
    print(f"[OK] Saved complete dataset JSON: {full_json_path}")
    
    # 2. Sections JSON
    sec_json_path = os.path.join(datasets_dir, "gzb_tdl_corridor_sections.json")
    with open(sec_json_path, "w", encoding="utf-8") as f:
        json.dump({"disclaimer": DISCLAIMER_LABEL, "sections": data["railway_sections"]}, f, indent=2)
    print(f"[OK] Saved 22 corridor sections JSON: {sec_json_path}")

    # 3. Tasks JSON & CSV (200 tasks)
    tasks_json_path = os.path.join(datasets_dir, "maintenance_tasks_200.json")
    with open(tasks_json_path, "w", encoding="utf-8") as f:
        json.dump({"disclaimer": DISCLAIMER_LABEL, "tasks": data["maintenance_tasks"]}, f, indent=2)
    print(f"[OK] Saved 200 maintenance tasks JSON: {tasks_json_path}")

    tasks_csv_path = os.path.join(datasets_dir, "maintenance_tasks_200.csv")
    if data["maintenance_tasks"]:
        headers = [k for k in data["maintenance_tasks"][0].keys() if k != "co_activity_departments"] + ["co_activity_departments"]
        with open(tasks_csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for t in data["maintenance_tasks"]:
                row = dict(t)
                row["co_activity_departments"] = ";".join(row.get("co_activity_departments", []))
                writer.writerow(row)
        print(f"[OK] Saved 200 maintenance tasks CSV: {tasks_csv_path}")

    # 4. Windows JSON & CSV (150 windows)
    win_json_path = os.path.join(datasets_dir, "block_windows_150.json")
    with open(win_json_path, "w", encoding="utf-8") as f:
        json.dump({"disclaimer": DISCLAIMER_LABEL, "block_windows": data["block_windows"]}, f, indent=2)
    print(f"[OK] Saved 150 block windows JSON: {win_json_path}")

    win_csv_path = os.path.join(datasets_dir, "block_windows_150.csv")
    if data["block_windows"]:
        headers = list(data["block_windows"][0].keys())
        with open(win_csv_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            for w in data["block_windows"]:
                writer.writerow(w)
        print(f"[OK] Saved 150 block windows CSV: {win_csv_path}")

    print("\nDataset Summary:")
    print(f"  * Users: {len(data['users'])}")
    print(f"  * Railway Sections: {len(data['railway_sections'])}")
    print(f"  * Maintenance Tasks: {len(data['maintenance_tasks'])}")
    print(f"  * Block Windows: {len(data['block_windows'])}")
    print(f"  * Disclaimer: {DISCLAIMER_LABEL}")


if __name__ == "__main__":
    export_datasets()
