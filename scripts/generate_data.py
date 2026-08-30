"""
COMPASS Demo Data Generation Script
Executes reproducible dataset generator and exports artifacts to datasets/ directory.
"""

import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from datasets.generate_synthetic_data import export_datasets


if __name__ == "__main__":
    print("=== COMPASS DEMO DATA GENERATOR ===")
    export_datasets()
    print("=== DATA GENERATION COMPLETE ===")
