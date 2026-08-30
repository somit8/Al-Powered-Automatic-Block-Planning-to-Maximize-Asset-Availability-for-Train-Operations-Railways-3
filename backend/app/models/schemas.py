"""
COMPASS Domain Schemas & Data Contracts
AI-Powered Automatic Block Planning to Maximize Asset Availability for Indian Railways
"""

from enum import Enum
from typing import List, Dict, Optional, Any
from pydantic import BaseModel, Field


class Department(str, Enum):
    ENGINEERING = "ENGINEERING"  # Civil / Permanent Way (P-Way) / Bridges
    ST = "S&T"                  # Signals & Telecommunications
    TRD = "TRD"                  # Traction Distribution / OHE Electrical
    OPERATIONS = "OPERATIONS"    # Operating / Traffic Control


class TrackType(str, Enum):
    UP_MAIN = "UP_MAIN"
    DOWN_MAIN = "DOWN_MAIN"
    THIRD_LINE = "THIRD_LINE"
    LOOP_LINE = "LOOP_LINE"
    YARD_LINE = "YARD_LINE"


class BlockType(str, Enum):
    TRAFFIC_BLOCK = "TRAFFIC_BLOCK"          # Full block on line (trains stopped or diverted)
    POWER_BLOCK = "POWER_BLOCK"              # OHE de-energized
    INTEGRATED_BLOCK = "INTEGRATED_BLOCK"    # Coordinated Traffic + Power + S&T
    SHADOW_BLOCK = "SHADOW_BLOCK"            # Maintenance executed within an existing primary block
    DISCONNECTION = "DISCONNECTION_NOTICE"   # S&T gear disconnected with signal bypass


class UrgencyLevel(str, Enum):
    EMERGENCY = "EMERGENCY"  # Immediate intervention (e.g., Rail fracture, OHE parting)
    HIGH = "HIGH"            # Within 24-48 hours (Ultrasonic flaw detection USFD defect, point failure)
    MEDIUM = "MEDIUM"        # Weekly cyclic block (Track tamping, OHE AOH)
    LOW = "LOW"              # Routine inspection & non-critical renewal


class TrainType(str, Enum):
    VANDE_BHARAT = "VANDE_BHARAT"            # Highest priority (Priority 1)
    RAJDHANI_SHATABDI = "RAJDHANI_SHATABDI"  # Super-premium (Priority 2)
    SUPERFAST_MAIL = "SUPERFAST_MAIL"        # Regular Express/SF (Priority 3)
    PASSENGER_MEMU = "PASSENGER_MEMU"        # Commuter local (Priority 4)
    FREIGHT_CONTAINER = "FREIGHT_CONTAINER"  # High-speed container (Priority 5)
    FREIGHT_BULK = "FREIGHT_BULK"            # Coal/Minerals/Rake (Priority 6)


class Direction(str, Enum):
    UP = "UP"      # Towards Northern/Western terminus
    DOWN = "DOWN"  # Away from Northern/Western terminus


class Station(BaseModel):
    code: str
    name: str
    km: float
    num_loop_lines: int = 2
    has_ohe_depot: bool = False
    has_pway_depot: bool = False
    has_tss: bool = False  # Traction Substation for independent OHE switching
    latitude: float
    longitude: float


class TrackSection(BaseModel):
    section_id: str
    from_station: str
    to_station: str
    track_type: TrackType
    start_km: float
    end_km: float
    length_km: float
    max_speed_kmph: int = 130
    default_headway_min: int = 6  # Automatic Block Signal (ABS) typical headway
    ohe_elementary_section: str
    coordinates: List[List[float]] = []  # GeoJSON style [[lon, lat], ...]


class TrainSchedule(BaseModel):
    train_no: str
    train_name: str
    train_type: TrainType
    direction: Direction
    priority_score: int = Field(ge=1, le=10) # 1 = highest (VB), 10 = lowest (bulk freight)
    departure_time_min: int  # Minutes from 00:00 (0..1440)
    scheduled_section_times: Dict[str, Dict[str, int]]  # {section_id: {"entry": min, "exit": min}}
    delay_penalty_per_min: int = 500  # Penalty in objective value per min delay
    can_divert_to_third_line: bool = True


class MaintenanceRequest(BaseModel):
    request_id: str
    department: Department
    title: str
    asset_id: str
    asset_name: str
    section_id: str
    track_type: TrackType
    start_km: float
    end_km: float
    
    # Timing requirements (in minutes from day start, 0..1440)
    required_duration_min: int
    min_duration_min: int
    earliest_start_min: int = 0
    latest_finish_min: int = 1440
    
    urgency_level: UrgencyLevel
    degradation_score: float = Field(ge=0.0, le=100.0, default=50.0) # Condition index
    tqi_score: Optional[float] = None # Track Quality Index (for P-Way)
    gmt_accumulated: Optional[float] = None # Gross Million Tonnes carried
    calculated_priority: float = 50.0
    priority_reasoning: str = ""
    
    # Inter-departmental coordination flags
    requires_power_block: bool = False
    requires_traffic_block: bool = True
    requires_s_and_t_disconnection: bool = False
    is_shadow_eligible: bool = True
    co_activity_allowed: List[Department] = [] # Departments that can work concurrently in same block
    
    # Machinery & manpower
    machinery: Optional[str] = None # e.g. "DUOMATIC Tamping Machine", "Tower Wagon", "BCM"
    speed_restriction_after_kmph: Optional[int] = None # Temporary Speed Restriction (TSR) left behind
    tsr_duration_hours: Optional[int] = None
    created_at: Optional[str] = None
    status: str = "PENDING"  # PENDING, APPROVED, OPTIMIZED, REJECTED


class ScheduledBlock(BaseModel):
    block_id: str
    section_id: str
    track_type: TrackType
    start_km: float
    end_km: float
    start_time_min: int
    end_time_min: int
    duration_min: int
    
    block_nature: str  # "JOINT_COORDINATED", "SINGLE_DEPARTMENT", "SHADOW_PARALLEL"
    primary_department: Department
    consolidated_requests: List[MaintenanceRequest]
    
    power_block_active: bool
    traffic_block_active: bool
    st_disconnection_active: bool
    
    machinery_deployed: List[str]
    caution_imposed_kmph: Optional[int] = None


class AffectedTrain(BaseModel):
    train_no: str
    train_name: str
    train_type: TrainType
    original_entry_min: int
    rescheduled_entry_min: int
    delay_min: int
    rerouted_track: Optional[str] = None
    delay_reason: str


class OptimizationMetrics(BaseModel):
    total_requests: int
    scheduled_requests: int
    unscheduled_requests: int
    fulfillment_rate_pct: float
    
    # Asset Availability & Productivity
    total_maintenance_hours_granted: float
    joint_coordinated_blocks_count: int
    single_dept_blocks_count: int
    coordination_ratio_pct: float  # (Joint / Total Blocks) * 100
    shadow_corridor_efficiency_gain_pct: float  # Extra work done without extra line blockage
    
    # Train Traffic Impact
    total_train_delay_minutes: int
    trains_affected_count: int
    punctuality_impact_pct: float  # Estimated drop or preservation in Section punctuality
    
    # Comparison Against Uncoordinated Baseline
    baseline_hours_required: float
    hours_saved_by_coordination: float
    availability_gain_pct: float


class OptimizationResult(BaseModel):
    status: str  # "OPTIMAL", "FEASIBLE", "INFEASIBLE", "NO_SOLUTION"
    solve_time_seconds: float
    scheduled_blocks: List[ScheduledBlock]
    unscheduled_requests: List[MaintenanceRequest]
    affected_trains: List[AffectedTrain]
    metrics: OptimizationMetrics
    solver_log: Optional[str] = None


class OptimizationConfig(BaseModel):
    horizon_start_min: int = 0
    horizon_end_min: int = 1440
    min_headway_min: int = 6
    max_train_delay_allowed_min: int = 45
    weight_priority: int = 100
    weight_joint_bundling: int = 150
    weight_train_delay_penalty: int = 10
    allow_divert_to_opposite_line: bool = True
