"""
COMPASS Mathematical Optimization Engine
Powered by Google OR-Tools CP-SAT Solver

Formulates and solves the Coordinated Multi-Department Block Scheduling Problem
integrating Civil/P-Way, S&T, and TRD constraints with Train Timetable Path Protection.
"""

import time
from typing import List, Dict, Tuple, Optional, Any
from ortools.sat.python import cp_model

from ..models.schemas import (
    MaintenanceRequest, TrainSchedule, TrackSection, ScheduledBlock,
    AffectedTrain, OptimizationMetrics, OptimizationResult, OptimizationConfig,
    Department, TrackType, TrainType, Direction
)


class BlockOptimizer:
    def __init__(self, config: Optional[OptimizationConfig] = None):
        self.config = config or OptimizationConfig()

    def optimize(
        self,
        requests: List[MaintenanceRequest],
        trains: List[TrainSchedule],
        sections: List[TrackSection],
    ) -> OptimizationResult:
        start_wall_time = time.time()
        
        # 1. Initialize CP-SAT Model
        model = cp_model.CpModel()
        horizon_start = self.config.horizon_start_min
        horizon_end = self.config.horizon_end_min
        
        # Section lookup
        section_map: Dict[str, TrackSection] = {s.section_id: s for s in sections}
        
        # 2. Decision Variables for Maintenance Requests
        req_is_scheduled: Dict[str, cp_model.IntVar] = {}
        req_start: Dict[str, cp_model.IntVar] = {}
        req_end: Dict[str, cp_model.IntVar] = {}
        
        for req in requests:
            r_id = req.request_id
            is_sched = model.NewBoolVar(f"sched_{r_id}")
            start_var = model.NewIntVar(
                max(horizon_start, req.earliest_start_min),
                min(horizon_end, req.latest_finish_min - req.min_duration_min),
                f"start_{r_id}"
            )
            duration = req.required_duration_min
            end_var = model.NewIntVar(
                max(horizon_start, req.earliest_start_min) + req.min_duration_min,
                min(horizon_end, req.latest_finish_min),
                f"end_{r_id}"
            )
            model.Add(end_var == start_var + duration).OnlyEnforceIf(is_sched)
            
            req_is_scheduled[r_id] = is_sched
            req_start[r_id] = start_var
            req_end[r_id] = end_var

        # 3. Cross-Departmental Synergy / Joint Bundling Variables
        # Identify pairs of requests that can share the same joint block window
        bundle_vars: Dict[Tuple[str, str], cp_model.IntVar] = {}
        
        for i in range(len(requests)):
            for j in range(i + 1, len(requests)):
                r1 = requests[i]
                r2 = requests[j]
                
                # Check spatial compatibility
                if r1.section_id == r2.section_id and r1.track_type == r2.track_type:
                    # Check departmental synergy
                    if (r1.department != r2.department and 
                        r1.is_shadow_eligible and r2.is_shadow_eligible and
                        (r2.department in r1.co_activity_allowed or not r1.co_activity_allowed) and
                        (r1.department in r2.co_activity_allowed or not r2.co_activity_allowed)):
                        
                        b_var = model.NewBoolVar(f"bundle_{r1.request_id}_{r2.request_id}")
                        bundle_vars[(r1.request_id, r2.request_id)] = b_var
                        
                        # If bundled, both must be scheduled and start at the same synchronized time
                        model.Add(req_start[r1.request_id] == req_start[r2.request_id]).OnlyEnforceIf(b_var)
                        model.AddImplication(b_var, req_is_scheduled[r1.request_id])
                        model.AddImplication(b_var, req_is_scheduled[r2.request_id])

        # 4. Section Disjunctive Constraints
        # For requests on the same section & track:
        # Either they are bundled together (start at same time), OR one completes before the other begins
        section_track_groups: Dict[Tuple[str, TrackType], List[MaintenanceRequest]] = {}
        for r in requests:
            key = (r.section_id, r.track_type)
            section_track_groups.setdefault(key, []).append(r)
            
        for (sec_id, trk_type), group in section_track_groups.items():
            for i in range(len(group)):
                for j in range(i + 1, len(group)):
                    r1 = group[i]
                    r2 = group[j]
                    pair_key = (r1.request_id, r2.request_id)
                    
                    r1_before_r2 = model.NewBoolVar(f"{r1.request_id}_before_{r2.request_id}")
                    r2_before_r1 = model.NewBoolVar(f"{r2.request_id}_before_{r1.request_id}")
                    
                    # r1 before r2: end_r1 <= start_r2
                    model.Add(req_end[r1.request_id] <= req_start[r2.request_id]).OnlyEnforceIf(
                        [r1_before_r2, req_is_scheduled[r1.request_id], req_is_scheduled[r2.request_id]]
                    )
                    # r2 before r1: end_r2 <= start_r1
                    model.Add(req_end[r2.request_id] <= req_start[r1.request_id]).OnlyEnforceIf(
                        [r2_before_r1, req_is_scheduled[r1.request_id], req_is_scheduled[r2.request_id]]
                    )
                    
                    if pair_key in bundle_vars:
                        b_var = bundle_vars[pair_key]
                        # One must precede the other OR they are bundled into the same synchronized window
                        model.Add(r1_before_r2 + r2_before_r1 + b_var >= 1).OnlyEnforceIf(
                            [req_is_scheduled[r1.request_id], req_is_scheduled[r2.request_id]]
                        )
                    else:
                        model.Add(r1_before_r2 + r2_before_r1 >= 1).OnlyEnforceIf(
                            [req_is_scheduled[r1.request_id], req_is_scheduled[r2.request_id]]
                        )

        # 5. Train Path Protection & Delay / Diversion Constraints
        train_delays: Dict[str, cp_model.IntVar] = {}
        train_diverted: Dict[Tuple[str, str], cp_model.IntVar] = {}
        
        for tr in trains:
            max_delay = self.config.max_train_delay_allowed_min
            if tr.train_type in [TrainType.VANDE_BHARAT, TrainType.RAJDHANI_SHATABDI]:
                max_delay = min(15, max_delay)
                
            delay_var = model.NewIntVar(0, max_delay, f"delay_{tr.train_no}")
            train_delays[tr.train_no] = delay_var
            
            # Check interaction between train schedule and maintenance blocks
            for r in requests:
                if not r.requires_traffic_block:
                    continue
                    
                if r.section_id in tr.scheduled_section_times:
                    sched_time = tr.scheduled_section_times[r.section_id]
                    t_entry = sched_time["entry"]
                    t_exit = sched_time["exit"]
                    
                    train_passes_before = model.NewBoolVar(f"tr_{tr.train_no}_before_{r.request_id}")
                    train_passes_after = model.NewBoolVar(f"tr_{tr.train_no}_after_{r.request_id}")
                    
                    model.Add(t_exit + delay_var <= req_start[r.request_id]).OnlyEnforceIf(
                        [train_passes_before, req_is_scheduled[r.request_id]]
                    )
                    model.Add(t_entry + delay_var >= req_end[r.request_id]).OnlyEnforceIf(
                        [train_passes_after, req_is_scheduled[r.request_id]]
                    )
                    
                    # If train can divert to 3rd line / loop line in this section
                    if tr.can_divert_to_third_line and "DER" in r.section_id or "KRJ" in r.section_id or "DKDE" in r.section_id:
                        divert_var = model.NewBoolVar(f"divert_{tr.train_no}_{r.request_id}")
                        train_diverted[(tr.train_no, r.request_id)] = divert_var
                        model.Add(train_passes_before + train_passes_after + divert_var >= 1).OnlyEnforceIf(
                            req_is_scheduled[r.request_id]
                        )
                    else:
                        model.Add(train_passes_before + train_passes_after >= 1).OnlyEnforceIf(
                            req_is_scheduled[r.request_id]
                        )

        # 6. Objective Formulation
        objective_terms = []
        
        # A. Maximize Scheduled Maintenance Priority
        for req in requests:
            weight = int(req.calculated_priority * self.config.weight_priority)
            objective_terms.append(req_is_scheduled[req.request_id] * weight)
            
        # B. Bonus for Cross-Departmental Coordinated Bundling
        for (r1_id, r2_id), b_var in bundle_vars.items():
            bonus = self.config.weight_joint_bundling * 120
            objective_terms.append(b_var * bonus)
            
        # C. Penalty for Train Delays
        for tr in trains:
            multiplier = max(1, 11 - tr.priority_score)
            penalty_coeff = int((tr.delay_penalty_per_min / 50.0) * multiplier * self.config.weight_train_delay_penalty)
            objective_terms.append(train_delays[tr.train_no] * (-penalty_coeff))
            
        # D. Small penalty for line diversions (minor loop caution)
        for (tr_no, r_id), d_var in train_diverted.items():
            objective_terms.append(d_var * (-500))
            
        model.Maximize(sum(objective_terms))

        # 7. Solve
        solver = cp_model.CpSolver()
        solver.parameters.max_time_in_seconds = 10.0
        solver.parameters.num_search_workers = 4
        solver_status = solver.Solve(model)
        
        solve_time = time.time() - start_wall_time
        
        # 8. Post-Process Results
        if solver_status in [cp_model.OPTIMAL, cp_model.FEASIBLE]:
            status_str = "OPTIMAL" if solver_status == cp_model.OPTIMAL else "FEASIBLE"
            
            scheduled_req_objs: List[MaintenanceRequest] = []
            unscheduled_req_objs: List[MaintenanceRequest] = []
            resolved_times: Dict[str, Tuple[int, int]] = {}
            
            for req in requests:
                r_id = req.request_id
                if solver.Value(req_is_scheduled[r_id]) == 1:
                    st_val = int(solver.Value(req_start[r_id]))
                    end_val = int(solver.Value(req_end[r_id]))
                    resolved_times[r_id] = (st_val, end_val)
                    
                    req_copy = req.model_copy()
                    req_copy.status = "OPTIMIZED"
                    scheduled_req_objs.append(req_copy)
                else:
                    req_copy = req.model_copy()
                    req_copy.status = "UNSCHEDULED"
                    unscheduled_req_objs.append(req_copy)

            # Consolidate requests into ScheduledBlocks by clustering matching start times on same section
            scheduled_blocks: List[ScheduledBlock] = []
            grouped_by_section: Dict[Tuple[str, TrackType, int], List[MaintenanceRequest]] = {}
            
            for req in scheduled_req_objs:
                st_val, end_val = resolved_times[req.request_id]
                key = (req.section_id, req.track_type, st_val)
                grouped_by_section.setdefault(key, []).append(req)
                
            for (sec_id, trk_type, st_time), req_group in grouped_by_section.items():
                end_time = max(resolved_times[r.request_id][1] for r in req_group)
                is_joint = len(req_group) > 1 or len({r.department for r in req_group}) > 1
                
                machinery = [r.machinery for r in req_group if r.machinery]
                cautions = [r.speed_restriction_after_kmph for r in req_group if r.speed_restriction_after_kmph]
                caution_val = min(cautions) if cautions else None
                
                blk = ScheduledBlock(
                    block_id=f"BLK_{'JOINT' if is_joint else 'SINGLE'}_{sec_id}_{len(scheduled_blocks) + 1:02d}",
                    section_id=sec_id,
                    track_type=trk_type,
                    start_km=min(r.start_km for r in req_group),
                    end_km=max(r.end_km for r in req_group),
                    start_time_min=st_time,
                    end_time_min=end_time,
                    duration_min=end_time - st_time,
                    block_nature="JOINT_COORDINATED" if is_joint else "SINGLE_DEPARTMENT",
                    primary_department=req_group[0].department,
                    consolidated_requests=req_group,
                    power_block_active=any(r.requires_power_block for r in req_group),
                    traffic_block_active=any(r.requires_traffic_block for r in req_group),
                    st_disconnection_active=any(r.requires_s_and_t_disconnection for r in req_group),
                    machinery_deployed=machinery,
                    caution_imposed_kmph=caution_val
                )
                scheduled_blocks.append(blk)

            # Process Affected Trains
            affected_trains: List[AffectedTrain] = []
            total_delay = 0
            for tr in trains:
                delay_val = int(solver.Value(train_delays[tr.train_no]))
                is_diverted = any(
                    solver.Value(train_diverted.get((tr.train_no, r.request_id), 0)) == 1
                    for r in requests if (tr.train_no, r.request_id) in train_diverted
                )
                
                if delay_val > 0 or is_diverted:
                    total_delay += delay_val
                    affected_trains.append(AffectedTrain(
                        train_no=tr.train_no,
                        train_name=tr.train_name,
                        train_type=tr.train_type,
                        original_entry_min=tr.departure_time_min,
                        rescheduled_entry_min=tr.departure_time_min + delay_val,
                        delay_min=delay_val,
                        rerouted_track="3RD_LINE_FREIGHT_CHORD" if is_diverted else None,
                        delay_reason="Diverted via 3rd Line Chord" if is_diverted else f"Regulated {delay_val} mins behind scheduled maintenance block"
                    ))

            # Compute Metrics
            total_hours_granted = sum(b.duration_min for b in scheduled_blocks) / 60.0
            joint_count = sum(1 for b in scheduled_blocks if b.block_nature == "JOINT_COORDINATED")
            single_count = sum(1 for b in scheduled_blocks if b.block_nature == "SINGLE_DEPARTMENT")
            coord_ratio = (joint_count / len(scheduled_blocks) * 100.0) if scheduled_blocks else 0.0
            
            baseline_hours = sum(r.required_duration_min for r in scheduled_req_objs) / 60.0
            hours_saved = max(0.0, baseline_hours - total_hours_granted)
            avail_gain = (hours_saved / baseline_hours * 100.0) if baseline_hours > 0 else 0.0
            shadow_efficiency = ((len(scheduled_req_objs) - len(scheduled_blocks)) / max(1, len(scheduled_req_objs))) * 100.0

            metrics = OptimizationMetrics(
                total_requests=len(requests),
                scheduled_requests=len(scheduled_req_objs),
                unscheduled_requests=len(unscheduled_req_objs),
                fulfillment_rate_pct=round((len(scheduled_req_objs) / len(requests)) * 100.0, 1),
                total_maintenance_hours_granted=round(total_hours_granted, 2),
                joint_coordinated_blocks_count=joint_count,
                single_dept_blocks_count=single_count,
                coordination_ratio_pct=round(coord_ratio, 1),
                shadow_corridor_efficiency_gain_pct=round(shadow_efficiency, 1),
                total_train_delay_minutes=total_delay,
                trains_affected_count=len(affected_trains),
                punctuality_impact_pct=round(max(0.0, 100.0 - (len(affected_trains) / len(trains) * 100.0)), 1),
                baseline_hours_required=round(baseline_hours, 2),
                hours_saved_by_coordination=round(hours_saved, 2),
                availability_gain_pct=round(avail_gain, 1)
            )

            return OptimizationResult(
                status=status_str,
                solve_time_seconds=round(solve_time, 3),
                scheduled_blocks=scheduled_blocks,
                unscheduled_requests=unscheduled_req_objs,
                affected_trains=affected_trains,
                metrics=metrics,
                solver_log=f"CP-SAT resolved in {solve_time:.3f}s. Objective value: {solver.ObjectiveValue()}"
            )
        else:
            return OptimizationResult(
                status="INFEASIBLE",
                solve_time_seconds=round(solve_time, 3),
                scheduled_blocks=[],
                unscheduled_requests=requests,
                affected_trains=[],
                metrics=OptimizationMetrics(
                    total_requests=len(requests),
                    scheduled_requests=0,
                    unscheduled_requests=len(requests),
                    fulfillment_rate_pct=0.0,
                    total_maintenance_hours_granted=0.0,
                    joint_coordinated_blocks_count=0,
                    single_dept_blocks_count=0,
                    coordination_ratio_pct=0.0,
                    shadow_corridor_efficiency_gain_pct=0.0,
                    total_train_delay_minutes=0,
                    trains_affected_count=0,
                    punctuality_impact_pct=100.0,
                    baseline_hours_required=0.0,
                    hours_saved_by_coordination=0.0,
                    availability_gain_pct=0.0
                ),
                solver_log="No feasible solution found satisfying all hard constraints."
            )
