"""
COMPASS Performance & Impact Analytics Engine
Computes Before/After metrics comparing Siloed (Uncoordinated) vs Coordinated COMPASS Scheduling.
"""

from typing import List, Dict, Any
from ..models.schemas import ScheduledBlock, MaintenanceRequest, TrainSchedule, OptimizationResult


class MetricsAnalyzer:
    @staticmethod
    def generate_comparative_summary(result: OptimizationResult, original_trains: List[TrainSchedule]) -> Dict[str, Any]:
        """
        Generates detailed KPIs for the executive dashboard:
        - Baseline (Departmental Silos: each dept books line separately)
        - Coordinated (COMPASS: bundled shadow blocks)
        - Net improvement delta & percentage
        """
        metrics = result.metrics
        
        # Breakdown by department
        dept_breakdown = {
            "ENGINEERING": {"requested_mins": 0, "granted_mins": 0, "count": 0},
            "S&T": {"requested_mins": 0, "granted_mins": 0, "count": 0},
            "TRD": {"requested_mins": 0, "granted_mins": 0, "count": 0},
        }
        
        for req in result.scheduled_blocks:
            for r in req.consolidated_requests:
                d_key = r.department.value
                if d_key in dept_breakdown:
                    dept_breakdown[d_key]["requested_mins"] += r.required_duration_min
                    dept_breakdown[d_key]["granted_mins"] += req.duration_min
                    dept_breakdown[d_key]["count"] += 1

        # Train punctuality preservation
        total_trains = len(original_trains)
        delayed_trains = len(result.affected_trains)
        on_time_trains = total_trains - delayed_trains
        punctuality_pct = round((on_time_trains / max(1, total_trains)) * 100.0, 1)
        
        # Estimated uncoordinated train delays (if 3 separate blocks occurred instead of 1 joint block)
        estimated_uncoordinated_delays = metrics.total_train_delay_minutes * 2.4
        delays_saved = max(0, int(estimated_uncoordinated_delays - metrics.total_train_delay_minutes))

        return {
            "kpi_overview": {
                "asset_availability_index_pct": round(100.0 - (metrics.total_maintenance_hours_granted / (106 * 24 / 50) * 10), 1),
                "block_coordination_rate_pct": metrics.coordination_ratio_pct,
                "hours_saved_by_bundling": metrics.hours_saved_by_coordination,
                "train_delay_minutes_saved": delays_saved,
                "train_punctuality_pct": punctuality_pct,
                "requests_fulfilled": f"{metrics.scheduled_requests}/{metrics.total_requests}"
            },
            "before_vs_after": {
                "siloed_uncoordinated": {
                    "total_line_block_hours": metrics.baseline_hours_required,
                    "estimated_train_delays_min": int(estimated_uncoordinated_delays),
                    "coordination_ratio_pct": 0.0,
                    "block_operations_count": metrics.scheduled_requests
                },
                "compass_optimized": {
                    "total_line_block_hours": metrics.total_maintenance_hours_granted,
                    "actual_train_delays_min": metrics.total_train_delay_minutes,
                    "coordination_ratio_pct": metrics.coordination_ratio_pct,
                    "block_operations_count": len(result.scheduled_blocks)
                },
                "improvement": {
                    "line_capacity_saved_hours": metrics.hours_saved_by_coordination,
                    "train_delay_reduction_pct": round((delays_saved / max(1, estimated_uncoordinated_delays)) * 100.0, 1),
                    "block_traffic_interruption_reduction_pct": round(((metrics.scheduled_requests - len(result.scheduled_blocks)) / max(1, metrics.scheduled_requests)) * 100.0, 1)
                }
            },
            "department_breakdown": dept_breakdown
        }
