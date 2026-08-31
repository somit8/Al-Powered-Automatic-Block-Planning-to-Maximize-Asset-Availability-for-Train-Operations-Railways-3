"""
COMPASS Synthetic Dataset Generator
SIH 2026 Problem Statement 26027: Indian Railways Automatic Block Planning

DISCLAIMER:
Synthetic demonstration data — not live Indian Railways data.
Generated using deterministic pseudo-random seed (26027) for full reproducibility.
"""

import random
import uuid
from datetime import datetime, timedelta, timezone
from typing import List, Dict, Any, Tuple


RANDOM_SEED = 26027
DISCLAIMER_LABEL = "Synthetic demonstration data — not live Indian Railways data."

# Stations across Northern / North Central Railway HDN-1 trunk route (160km corridor)
STATION_METADATA = [
    {"code": "GZB", "name": "Ghaziabad Junction", "km": 0.0, "lat": 28.6678, "lon": 77.4287},
    {"code": "MPE", "name": "Maripat", "km": 12.4, "lat": 28.5830, "lon": 77.5140},
    {"code": "DER", "name": "Dadri Junction (DFCCIL Chord)", "km": 19.8, "lat": 28.5480, "lon": 77.5620},
    {"code": "BRKY", "name": "Boraki", "km": 25.1, "lat": 28.5020, "lon": 77.6010},
    {"code": "AJR", "name": "Ajaibpur", "km": 30.2, "lat": 28.4610, "lon": 77.6390},
    {"code": "DKDE", "name": "Dankaur", "km": 39.5, "lat": 28.3690, "lon": 77.7020},
    {"code": "WAIR", "name": "Wair", "km": 49.0, "lat": 28.2910, "lon": 77.7550},
    {"code": "CHL", "name": "Chola", "km": 56.7, "lat": 28.2320, "lon": 77.8010},
    {"code": "KRJ", "name": "Khurja Junction", "km": 70.3, "lat": 28.1880, "lon": 77.8890},
    {"code": "SOM", "name": "Somna", "km": 88.6, "lat": 28.0210, "lon": 77.9620},
    {"code": "KLA", "name": "Kulwa", "km": 97.4, "lat": 27.9540, "lon": 78.0120},
    {"code": "ALJN", "name": "Aligarh Junction", "km": 106.0, "lat": 27.8974, "lon": 78.0880},
    {"code": "HRS", "name": "Hathras Junction", "km": 136.0, "lat": 27.6010, "lon": 78.1820},
    {"code": "TDL", "name": "Tundla Junction", "km": 160.0, "lat": 27.2080, "lon": 78.2390}
]

CIVIL_TASK_TEMPLATES = [
    ("DUOMATIC Continuous Track Tamping & Alignment", "TRACK_PLAIN", 180, 150, "DUOMATIC 09-32 CSM Tamping Machine", 75, 24, False, True, False, True, ["S_AND_T", "TRACTION"]),
    ("Ballast Cleaning Machine (BCM) Deep Screening", "TRACK_PLAIN", 240, 200, "BCM RM-80 + Dynamic Stabilizer", 30, 72, True, True, False, True, ["S_AND_T", "TRACTION"]),
    ("Thick Web Switch (TWS) & Turnout 1-in-12 Renewal", "TURNOUT_1IN12", 210, 180, "T-28 Point Crane Machine", 45, 48, False, True, True, True, ["S_AND_T", "TRACTION"]),
    ("Rail Grinding Machine (RGM) Profile Restoration", "TRACK_PLAIN", 210, 180, "72-Stone Rail Grinder RGM-11", 90, 12, False, True, False, True, ["TRACTION"]),
    ("USFD Detected Weld Crack Cutting & AT Weld Insertion", "RAIL_JOINT", 90, 75, "Alumino-Thermic Weld Squad Kit", 30, 12, False, True, False, False, []),
    ("Through Sleeper Renewal (TSR) & Elastic Fastening", "TRACK_PLAIN", 180, 150, "P-Way Gang & Portal Crane", 50, 36, False, True, False, True, ["S_AND_T"]),
    ("De-stressing of Long Welded Rails (LWR)", "TRACK_PLAIN", 150, 120, "Rail Tensor & Heating Equipment", 60, 24, False, True, False, True, ["S_AND_T"]),
    ("Bridge Girder Bearing Inspection & Rivet Testing", "BRIDGE_GIRDER", 120, 90, "Bridge Inspection Unit (MBIU)", 45, 12, False, True, False, True, ["TRACTION"])
]

ST_TASK_TEMPLATES = [
    ("Point Machine 143B Overhaul & Lubrication", "POINT_MACHINE", 150, 120, "S&T Tool Van & Megger Kit", None, None, False, True, True, True, ["ENGINEERING", "TRACTION"]),
    ("Digital Axle Counter (SSDAC) Sensor Head Calibration", "AXLE_COUNTER", 120, 90, "Sensor Testing Terminal", None, None, False, True, True, True, ["ENGINEERING", "TRACTION"]),
    ("Electronic Interlocking (EI) Drive Card Replacement", "EI_RACK", 180, 150, "EI Diagnostic Laptop & Jigs", None, None, False, True, True, True, ["ENGINEERING", "TRACTION"]),
    ("Track Circuit Bonding & Glued Joint Meggering", "TRACK_CIRCUIT", 120, 90, "High-Voltage Megger & Shunt Meters", None, None, False, True, True, True, ["ENGINEERING"]),
    ("Automatic Signaling Aspect Lamp & Relay Renewal", "SIGNAL_POST", 90, 60, "Signal Ladder & Lux Meter", None, None, False, False, True, True, ["ENGINEERING", "TRACTION"]),
    ("Block Instrument Line Wire Overhaul & Earthing Audit", "BLOCK_PANEL", 120, 90, "Telecom Cable Splicer Kit", None, None, False, False, False, True, ["TRACTION"]),
    ("KAVACH (Train Collision Avoidance) Track Tag Testing", "KAVACH_RFID", 90, 60, "KAVACH Portable Reader Unit", None, None, False, False, False, True, ["ENGINEERING", "TRACTION"])
]

TRD_TASK_TEMPLATES = [
    ("OHE Annual Overhaul (AOH) & Cantilever Adjustment", "OHE_CANTILEVER", 180, 150, "8-Wheeler Diesel Tower Wagon (RU)", None, None, True, True, False, True, ["ENGINEERING", "S_AND_T"]),
    ("Section Insulator Replacement & Spark Gap Audit", "OHE_INSULATOR", 150, 120, "Tower Wagon RU-402", None, None, True, True, False, True, ["ENGINEERING", "S_AND_T"]),
    ("OHE Contact Wire Height & Stagger Verification", "OHE_CATENARY", 150, 120, "Laser Contact Stagger Gauge", None, None, True, True, False, True, ["ENGINEERING"]),
    ("TSS 220kV/25kV Feeder Circuit Breaker Overhaul", "TSS_TRANSFORMER", 180, 150, "TSS Maintenance Van", None, None, True, False, False, True, ["ENGINEERING", "S_AND_T"]),
    ("Neutral Section Polytetrafluoroethylene (PTFE) Inspection", "OHE_NEUTRAL_SEC", 120, 90, "OHE Tower Car", None, None, True, True, False, True, ["ENGINEERING"]),
    ("OHE Crossover Jumpering & Dropper Replacement", "OHE_CROSSOVER", 120, 90, "Ladder Trolley & Grounding Rods", None, None, True, True, False, True, ["ENGINEERING", "S_AND_T"]),
    ("Substation Lightning Arrester Breakdown Resistance Test", "TSS_FEEDER", 90, 60, "Surge Testing Set", None, None, True, False, False, True, ["S_AND_T"])
]


def generate_synthetic_dataset(seed: int = RANDOM_SEED) -> Dict[str, Any]:
    """
    Generates a deterministic synthetic dataset containing:
    - 20 Railway Sections (Phase 3 requirement)
    - 200 Maintenance Tasks (Multi-department, co-located bundles, overdue risks, conflicting constraints)
    - 150 Block Windows (Night, shadow, emergency, opportunity, capacity-constrained, cancelled)
    - 6 Users

    Phase 3 Intentional Features:
    1. Same-section tasks from multiple departments
    2. Compatible tasks that can be consolidated
    3. Conflicting tasks
    4. Critical overdue tasks
    5. Windows with insufficient capacity
    6. Cancelled/unavailable windows
    7. Different priorities
    """
    rng = random.Random(seed)
    base_date = datetime(2026, 8, 31, 0, 0, 0, tzinfo=timezone.utc)

    # 1. Generate Users
    users = [
        {
            "id": str(uuid.UUID(int=1)),
            "email": "sr_den_coord@ncr.railnet.gov.in",
            "full_name": "Rajesh Sharma, IRSE",
            "designation": "Sr. DEN (Coordination)",
            "role": "DEPARTMENT_OFFICER",
            "department": "ENGINEERING",
            "division": "PRAYAGRAJ",
            "zone": "NCR"
        },
        {
            "id": str(uuid.UUID(int=2)),
            "email": "sr_dste_gzb@ncr.railnet.gov.in",
            "full_name": "Priya Varma, IRSSE",
            "designation": "Sr. DSTE (Telecom & Signals)",
            "role": "DEPARTMENT_OFFICER",
            "department": "S_AND_T",
            "division": "PRAYAGRAJ",
            "zone": "NCR"
        },
        {
            "id": str(uuid.UUID(int=3)),
            "email": "sr_dee_trd@ncr.railnet.gov.in",
            "full_name": "Amitabh Mukherjee, IRSEE",
            "designation": "Sr. DEE (Traction/TRD)",
            "role": "DEPARTMENT_OFFICER",
            "department": "TRACTION",
            "division": "PRAYAGRAJ",
            "zone": "NCR"
        },
        {
            "id": str(uuid.UUID(int=4)),
            "email": "cpc_control@ncr.railnet.gov.in",
            "full_name": "Sanjay Gupta",
            "designation": "Chief Power Controller / Dy. COM",
            "role": "CONTROLLER",
            "department": "OPERATIONS",
            "division": "PRAYAGRAJ",
            "zone": "NCR"
        },
        {
            "id": str(uuid.UUID(int=5)),
            "email": "den_track_aljn@ncr.railnet.gov.in",
            "full_name": "Vikram Singh, IRSE",
            "designation": "DEN (Track/Aligarh)",
            "role": "FIELD_ENGINEER",
            "department": "ENGINEERING",
            "division": "PRAYAGRAJ",
            "zone": "NCR"
        },
        {
            "id": str(uuid.UUID(int=6)),
            "email": "dee_ohe_krj@ncr.railnet.gov.in",
            "full_name": "Ananya Roy, IRSEE",
            "designation": "DEE (OHE Maintenance/Khurja)",
            "role": "FIELD_ENGINEER",
            "department": "TRACTION",
            "division": "PRAYAGRAJ",
            "zone": "NCR"
        }
    ]

    # 2. Generate Exactly 22 Railway Sections
    sections = []
    section_index = 1
    
    for i in range(len(STATION_METADATA) - 1):
        s_from = STATION_METADATA[i]
        s_to = STATION_METADATA[i+1]
        length = round(s_to["km"] - s_from["km"], 2)
        
        # UP Line
        sec_up = {
            "id": str(uuid.UUID(int=1000 + section_index)),
            "section_code": f"SEC_{s_from['code']}_{s_to['code']}_UP",
            "name": f"{s_from['name']} to {s_to['name']} UP Main",
            "from_station_code": s_from["code"],
            "to_station_code": s_to["code"],
            "track_type": "UP_MAIN",
            "start_km": s_from["km"],
            "end_km": s_to["km"],
            "length_km": length,
            "max_speed_kmph": 130,
            "default_headway_min": 6,
            "ohe_elementary_section": f"ES_UP_{s_from['code']}_{s_to['code']}",
            "coordinates": [[s_from["lon"], s_from["lat"]], [s_to["lon"], s_to["lat"]]]
        }
        sections.append(sec_up)
        section_index += 1
        
        # DOWN Line
        sec_dn = {
            "id": str(uuid.UUID(int=1000 + section_index)),
            "section_code": f"SEC_{s_from['code']}_{s_to['code']}_DN",
            "name": f"{s_from['name']} to {s_to['name']} DOWN Main",
            "from_station_code": s_from["code"],
            "to_station_code": s_to["code"],
            "track_type": "DOWN_MAIN",
            "start_km": s_from["km"],
            "end_km": s_to["km"],
            "length_km": length,
            "max_speed_kmph": 130,
            "default_headway_min": 6,
            "ohe_elementary_section": f"ES_DN_{s_from['code']}_{s_to['code']}",
            "coordinates": [[s_from["lon"], s_from["lat"]], [s_to["lon"], s_to["lat"]]]
        }
        sections.append(sec_dn)
        section_index += 1

        # Stop once we have reached 22 sections
        if len(sections) >= 22:
            break

    # Add Dedicated Freight 3rd Line chord sections
    if len(sections) < 22:
        for i in range(2, 6):
            s_from = STATION_METADATA[i]
            s_to = STATION_METADATA[i+1]
            length = round(s_to["km"] - s_from["km"], 2)
            sections.append({
                "id": str(uuid.UUID(int=1000 + section_index)),
                "section_code": f"SEC_{s_from['code']}_{s_to['code']}_3L",
                "name": f"{s_from['name']} to {s_to['name']} 3rd Line (Freight Chord)",
                "from_station_code": s_from["code"],
                "to_station_code": s_to["code"],
                "track_type": "THIRD_LINE",
                "start_km": s_from["km"],
                "end_km": s_to["km"],
                "length_km": length,
                "max_speed_kmph": 100,
                "default_headway_min": 8,
                "ohe_elementary_section": f"ES_3L_{s_from['code']}_{s_to['code']}",
                "coordinates": [[s_from["lon"] + 0.001, s_from["lat"] + 0.001], [s_to["lon"] + 0.001, s_to["lat"] + 0.001]]
            })
            section_index += 1
            if len(sections) >= 22:
                break

    sections = sections[:22]

    # 3. Generate Exactly 150 Block Windows
    windows = []
    window_types = ["REGULAR_NIGHT", "CORRIDOR_SHADOW", "EMERGENCY_WINDOW", "OPPORTUNITY_WINDOW"]
    
    for w_idx in range(1, 151):
        sec = rng.choice(sections)
        # Dates span across 7 days: day 0 to day 6
        day_offset = (w_idx % 7)
        win_date = base_date + timedelta(days=day_offset)
        
        # Decide window shift
        shift_type = rng.choice(window_types)
        
        if shift_type == "REGULAR_NIGHT":
            st_hour = rng.choice([1, 2])
            duration_mins = rng.choice([180, 210, 240, 270])
        elif shift_type == "CORRIDOR_SHADOW":
            st_hour = rng.choice([11, 12, 13])
            duration_mins = rng.choice([120, 150, 180, 210])
        elif shift_type == "OPPORTUNITY_WINDOW":
            st_hour = rng.choice([6, 9, 15, 20])
            duration_mins = rng.choice([90, 120, 150])
        else: # EMERGENCY_WINDOW
            st_hour = rng.randint(0, 22)
            duration_mins = rng.choice([60, 90, 120])
            
        st_minute = rng.choice([0, 15, 30, 45])
        start_time = win_date + timedelta(hours=st_hour, minutes=st_minute)
        end_time = start_time + timedelta(minutes=duration_mins)
        
        # Scenario 5 & 6: Intentional Insufficient Capacity and Cancelled/Reserved Statuses
        if w_idx % 12 == 0:
            status = "CANCELLED"
            remarks = "Cancelled due to high-priority VVIP rake movement and coal parcel convoy."
        elif w_idx % 8 == 0:
            status = "RESERVED"
            remarks = "Reserved for emergency track monitoring car run (OMS-2000)."
        elif w_idx % 15 == 0:
            status = "AVAILABLE"
            duration_mins = 60 # Insufficient capacity for heavy tasks (Scenario 5)
            end_time = start_time + timedelta(minutes=60)
            remarks = "Short tight window: 60 minutes only."
        else:
            status = "AVAILABLE"
            remarks = "Scheduled timetable gap window."
            
        windows.append({
            "id": str(uuid.UUID(int=3000 + w_idx)),
            "section_id": sec["id"],
            "window_date": win_date.date().isoformat(),
            "start_time": start_time.isoformat(),
            "end_time": end_time.isoformat(),
            "available_duration_minutes": duration_mins,
            "window_type": shift_type,
            "availability_status": status,
            "primary_track": sec["track_type"],
            "remarks": remarks
        })

    # 4. Generate Exactly 200 Maintenance Tasks
    tasks = []
    
    # We will build tasks with explicit clustering on certain sections to ensure:
    # 1. Multi-department co-located bundles (Engineering + S&T + TRD on same section)
    # 2. Compatible vs Conflicting tasks
    # 3. Critical overdue tasks
    # 4. Varied priority tiers and criticality
    
    for t_idx in range(1, 201):
        # Pick department
        dept_choice = rng.choice(["ENGINEERING", "S_AND_T", "TRACTION"])
        
        # Cluster tasks in first 8 sections heavily for dense joint opportunities (Scenario 1 & 2)
        if t_idx <= 120:
            sec = sections[t_idx % 8]
        else:
            sec = rng.choice(sections)
            
        track_type = sec["track_type"]
        sec_start = sec["start_km"]
        sec_end = sec["end_km"]
        
        # Template selection
        if dept_choice == "ENGINEERING":
            tmpl = rng.choice(CIVIL_TASK_TEMPLATES)
            created_by = str(uuid.UUID(int=1))
            source_sys = rng.choice(["TMS", "TMS", "USFD_SQUAD", "MANUAL_ENTRY"])
        elif dept_choice == "S_AND_T":
            tmpl = rng.choice(ST_TASK_TEMPLATES)
            created_by = str(uuid.UUID(int=2))
            source_sys = rng.choice(["SMMS", "SMMS", "EI_DIAGNOSTIC", "MANUAL_ENTRY"])
        else: # TRACTION
            tmpl = rng.choice(TRD_TASK_TEMPLATES)
            created_by = str(uuid.UUID(int=3))
            source_sys = rng.choice(["TDMS", "TDMS", "SCADA_ALARM", "MANUAL_ENTRY"])
            
        title, asset_type, req_dur, min_dur, machine, caution, tsr_hrs, req_pb, req_tb, req_st, shadow_ok, co_depts = tmpl
        
        # Calculate task chainage
        start_km = round(sec_start + (rng.random() * (sec_end - sec_start) * 0.7), 2)
        end_km = round(min(sec_end, start_km + rng.uniform(0.5, 3.5)), 2)
        
        # Overdue days & Criticality scenarios (Scenario 4)
        if t_idx % 14 == 0:
            # Critical Overdue Task
            criticality = "CRITICAL"
            safety_risk = "EXTREME"
            overdue_days = rng.randint(25, 75)
            priority_tier = "EMERGENCY"
            priority_score = round(rng.uniform(92.0, 99.5), 1)
            reason = f"CRITICAL OVERDUE ({overdue_days} days past threshold). Safety risk elevated under HDN express loading."
            shadow_ok = False # Conflicting isolated requirement (Scenario 3)
            co_depts = []
        elif t_idx % 5 == 0:
            criticality = "HIGH"
            safety_risk = "HIGH"
            overdue_days = rng.randint(10, 24)
            priority_tier = "P1"
            priority_score = round(rng.uniform(80.0, 91.5), 1)
            reason = f"Overdue cyclic inspection ({overdue_days} days). High track density sector."
        elif t_idx % 3 == 0:
            criticality = "MEDIUM"
            safety_risk = "MODERATE"
            overdue_days = rng.randint(1, 9)
            priority_tier = "P2"
            priority_score = round(rng.uniform(65.0, 79.5), 1)
            reason = "Cyclic routine block request within standard schedule window."
        else:
            criticality = "LOW"
            safety_risk = "LOW"
            overdue_days = 0
            priority_tier = "P3"
            priority_score = round(rng.uniform(45.0, 64.5), 1)
            reason = "Preventative routine maintenance and visual inspection."

        # Random GMT and TQI for P-Way
        gmt = round(rng.uniform(25.0, 75.0), 2) if dept_choice == "ENGINEERING" else None
        tqi = round(rng.uniform(32.0, 58.0), 2) if dept_choice == "ENGINEERING" else None

        tasks.append({
            "id": str(uuid.UUID(int=5000 + t_idx)),
            "task_code": f"TASK_{dept_choice[:3]}_{2026}_{t_idx:03d}",
            "department": dept_choice,
            "section_id": sec["id"],
            "title": f"{title} [{sec['from_station_code']}-{sec['to_station_code']}]",
            "description": f"{title} on {track_type} between KM {start_km} and KM {end_km}.",
            "asset_id": f"AST_{dept_choice[:3]}_{sec['from_station_code']}_{t_idx:03d}",
            "asset_type": asset_type,
            "start_km": start_km,
            "end_km": end_km,
            "track_type": track_type,
            "duration_minutes": req_dur,
            "min_duration_minutes": min_dur,
            "criticality": criticality,
            "safety_risk": safety_risk,
            "overdue_days": overdue_days,
            "gmt_accumulated": gmt,
            "tqi_score": tqi,
            "source_system": source_sys,
            "status": "PENDING",
            "priority_score": priority_score,
            "priority_tier": priority_tier,
            "priority_explanation": reason,
            "requires_power_block": req_pb,
            "requires_traffic_block": req_tb,
            "requires_st_disconnection": req_st,
            "is_shadow_eligible": shadow_ok,
            "co_activity_departments": co_depts,
            "machinery_required": machine,
            "speed_restriction_after_kmph": caution,
            "tsr_duration_hours": tsr_hrs,
            "created_by": created_by,
            "disclaimer": DISCLAIMER_LABEL
        })

    return {
        "metadata": {
            "disclaimer": DISCLAIMER_LABEL,
            "generated_at": datetime.now(timezone.utc).isoformat(),
            "random_seed": RANDOM_SEED,
            "total_users": len(users),
            "total_sections": len(sections),
            "total_block_windows": len(windows),
            "total_maintenance_tasks": len(tasks),
            "departments": ["ENGINEERING", "S_AND_T", "TRACTION", "OPERATIONS"],
            "corridor": "Ghaziabad (GZB) - Khurja (KRJ) - Aligarh (ALJN) - Tundla (TDL) HDN-1 Trunk"
        },
        "users": users,
        "railway_sections": sections,
        "block_windows": windows,
        "maintenance_tasks": tasks
    }
