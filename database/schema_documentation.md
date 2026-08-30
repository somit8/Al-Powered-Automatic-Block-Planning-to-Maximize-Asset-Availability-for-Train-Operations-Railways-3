# COMPASS Database Architecture & Schema Documentation

**Smart India Hackathon 2026 — Problem Statement 26027**  
*AI-Powered Automatic Block Planning to Maximize Asset Availability for Train Operations on Indian Railways.*

---

## 1. Relational Entity-Relationship (ER) Overview

COMPASS unifies maintenance planning across **Engineering (P-Way/Civil)**, **S&T (Signals & Telecom)**, and **Traction (TRD/OHE Electrical)**.

```mermaid
erDiagram
    USERS ||--o{ MAINTENANCE_TASKS : "created_by"
    USERS ||--o{ BLOCK_PLANS : "created_by / approved_by"
    USERS ||--o{ MESSAGES : "sender"
    USERS ||--o{ NOTIFICATIONS : "user_id"
    USERS ||--o{ OPTIMIZATION_RUNS : "initiated_by"
    
    RAILWAY_SECTIONS ||--o{ MAINTENANCE_TASKS : "section_id"
    RAILWAY_SECTIONS ||--o{ BLOCK_WINDOWS : "section_id"
    RAILWAY_SECTIONS ||--o{ PLAN_ASSIGNMENTS : "section_id"
    
    BLOCK_PLANS ||--o{ PLAN_ASSIGNMENTS : "plan_id"
    BLOCK_PLANS ||--o{ MESSAGES : "plan_id"
    BLOCK_PLANS ||--o{ OPTIMIZATION_RUNS : "plan_id"
    
    BLOCK_WINDOWS ||--o{ PLAN_ASSIGNMENTS : "block_window_id"
    
    PLAN_ASSIGNMENTS ||--o{ PLAN_ASSIGNMENT_TASKS : "assignment_id"
    MAINTENANCE_TASKS ||--o{ PLAN_ASSIGNMENT_TASKS : "task_id"
    
    PLAN_ASSIGNMENTS ||--o{ MESSAGES : "assignment_id"
```

---

## 2. Table Specifications

### 1. `users`
Stores authenticated railway officers, section controllers, and field engineers.
- **`id`** (`UUID`, PK): Unique user identifier.
- **`email`** (`VARCHAR(255)`, Unique, Indexed): Official railway email address.
- **`full_name`** (`VARCHAR(255)`): Officer name.
- **`designation`** (`VARCHAR(100)`): e.g. *Sr. DEN (Coord)*, *Sr. DSTE*, *Sr. DEE (TRD)*, *Chief Controller*.
- **`role`** (`VARCHAR(50)`): `ADMIN`, `CONTROLLER`, `DEPARTMENT_OFFICER`, `FIELD_ENGINEER`.
- **`department`** (`ENUM`): `ENGINEERING`, `S_AND_T`, `TRACTION`, `OPERATIONS`.
- **`division`** & **`zone`** (`VARCHAR(50)`): e.g. `PRAYAGRAJ`, `NCR`.
- **`is_active`** (`BOOLEAN`): Active account status.
- **`created_at`** / **`updated_at`** (`TIMESTAMPTZ`).

---

### 2. `railway_sections`
Physical and operational topology of railway tracks and signaling blocks.
- **`id`** (`UUID`, PK): Unique section identifier.
- **`section_code`** (`VARCHAR(50)`, Unique, Indexed): e.g. `SEC_GZB_MPE_UP`.
- **`name`** (`VARCHAR(255)`): Human-readable corridor name.
- **`from_station_code`** / **`to_station_code`** (`VARCHAR(10)`): Boundary station codes (e.g. `GZB`, `ALJN`).
- **`track_type`** (`ENUM`): `UP_MAIN`, `DOWN_MAIN`, `THIRD_LINE`, `LOOP_LINE`, `YARD_LINE`.
- **`start_km`** / **`end_km`** (`NUMERIC(7,3)`): Kilometric chainage.
- **`length_km`** (`NUMERIC(7,3)`): Section length in km.
- **`max_speed_kmph`** (`INTEGER`): Section sectional speed limit (e.g. 130 km/h).
- **`default_headway_min`** (`INTEGER`): Automatic Block Signaling (ABS) headway (default 6 mins).
- **`ohe_elementary_section`** (`VARCHAR(100)`): Electrical isolation sector ID.
- **`coordinates`** (`JSONB`): GeoJSON coordinate line string for MapLibre rendering.

---

### 3. `maintenance_tasks`
Maintenance demands submitted by Engineering, S&T, and Traction departments.
- **`id`** (`UUID`, PK): Unique task identifier.
- **`task_code`** (`VARCHAR(50)`, Unique, Indexed): e.g. `TASK_ENG_2026_001`.
- **`department`** (`ENUM`): `ENGINEERING`, `S_AND_T`, `TRACTION`.
- **`section_id`** (`UUID`, FK $\to$ `railway_sections`): Target track section.
- **`title`** & **`description`** (`VARCHAR`, `TEXT`): Maintenance scope of work.
- **`asset_id`** & **`asset_type`** (`VARCHAR(100)`): Target equipment (e.g. `POINT_MACHINE`, `OHE_CANTILEVER`).
- **`duration_minutes`** & **`min_duration_minutes`** (`INTEGER`): Required and minimum permissible block durations.
- **`earliest_start_time`** & **`latest_finish_time`** (`TIMESTAMPTZ`): Requested time envelope.
- **Prioritization Drivers**:
  - **`criticality`**: `CRITICAL`, `HIGH`, `MEDIUM`, `LOW`.
  - **`safety_risk`**: `EXTREME`, `HIGH`, `MODERATE`, `LOW`.
  - **`overdue_days`**: Days elapsed past scheduled maintenance cycle.
  - **`gmt_accumulated`**: Gross Million Tonnes carried on track.
  - **`tqi_score`**: Track Quality Index.
  - **`source_system`**: `TMS`, `SMMS`, `TDMS`, `USFD_SQUAD`, `MANUAL_ENTRY`.
- **Calculated Prioritization**:
  - **`status`**: `PENDING`, `APPROVED`, `SCHEDULED`, `COMPLETED`, `REJECTED`.
  - **`priority_score`** (`NUMERIC(5,2)`): 0.0 to 100.0 (ML / Rule-based score).
  - **`priority_tier`**: `EMERGENCY`, `P1`, `P2`, `P3`, `P4`.
  - **`priority_explanation`** (`TEXT`): Explainability rationale.
- **Cross-Departmental Flags**:
  - **`requires_power_block`** (`BOOLEAN`): OHE power cutoff required.
  - **`requires_traffic_block`** (`BOOLEAN`): Train stoppage/diversion required.
  - **`requires_st_disconnection`** (`BOOLEAN`): Signal bypass required.
  - **`is_shadow_eligible`** (`BOOLEAN`): Can be co-scheduled with other departments.
  - **`co_activity_departments`** (`ENUM[]`): Allowed concurrent departments.
- **Machinery & Post-Block Caution**:
  - **`machinery_required`** (`VARCHAR(255)`): e.g. *DUOMATIC 09-32 CSM*, *BCM RM-80*, *Tower Wagon*.
  - **`speed_restriction_after_kmph`** & **`tsr_duration_hours`**: Temporary speed restrictions left after block.

---

### 4. `block_windows`
Available track maintenance windows identified from train timetable gaps.
- **`id`** (`UUID`, PK).
- **`section_id`** (`UUID`, FK $\to$ `railway_sections`).
- **`window_date`** (`DATE`).
- **`start_time`** & **`end_time`** (`TIMESTAMPTZ`).
- **`available_duration_minutes`** (`INTEGER`).
- **`window_type`** (`ENUM`): `REGULAR_NIGHT`, `CORRIDOR_SHADOW`, `EMERGENCY_WINDOW`, `OPPORTUNITY_WINDOW`.
- **`availability_status`** (`ENUM`): `AVAILABLE`, `RESERVED`, `UTILIZED`, `CANCELLED`.
- **`primary_track`** (`ENUM`): Track type.

---

### 5. `block_plans`
Consolidated master block schedules generated by CP-SAT solver and approved by Traffic Control.
- **`id`** (`UUID`, PK).
- **`plan_code`** (`VARCHAR(50)`, Unique).
- **`plan_date`** (`DATE`).
- **`status`** (`ENUM`): `DRAFT`, `OPTIMIZED`, `APPROVED_BY_CONTROL`, `PUBLISHED`, `IN_EXECUTION`, `COMPLETED`.
- **Plan KPIs**:
  - **`total_blocks`**, **`total_duration_minutes`**.
  - **`hours_saved_by_bundling`** (`NUMERIC(6,2)`): Line capacity saved.
  - **`coordination_ratio_pct`** (`NUMERIC(5,2)`): % of joint blocks.
  - **`punctuality_impact_pct`** (`NUMERIC(5,2)`): Corridor punctuality index.
  - **`trains_regulated_count`**, **`total_train_delay_minutes`**.

---

### 6. `plan_assignments` & `plan_assignment_tasks`
Concrete scheduled block operations on the physical line (supporting joint multi-department bundles).
- **`id`** (`UUID`, PK).
- **`plan_id`** (`UUID`, FK $\to$ `block_plans`).
- **`block_window_id`** (`UUID`, FK $\to$ `block_windows`).
- **`section_id`** (`UUID`, FK $\to$ `railway_sections`).
- **`start_time`** & **`end_time`** (`TIMESTAMPTZ`).
- **`block_nature`** (`ENUM`): `SINGLE_DEPARTMENT`, `JOINT_COORDINATED`, `SHADOW_PARALLEL`.
- **`primary_department`** (`ENUM`).
- **`power_block_active`**, **`traffic_block_active`**, **`st_disconnection_active`** (`BOOLEAN`).
- **`plan_assignment_tasks`** (Join Table): Links multiple tasks (e.g. Civil Tamping + S&T Sensor + OHE Insulator) to one single `plan_assignment`.

---

### 7. `messages`
Real-time cross-departmental coordination channel for discussing shadow blocks and joint approvals.
- **`id`** (`UUID`, PK).
- **`sender_id`** (`UUID`, FK $\to$ `users`).
- **`department`** (`ENUM`).
- **`plan_id`** (`UUID`, FK $\to$ `block_plans`, Optional).
- **`assignment_id`** (`UUID`, FK $\to$ `plan_assignments`, Optional).
- **`message_text`** (`TEXT`).
- **`read_status`** (`BOOLEAN`, Indexed for unread queries).
- **`created_at`** (`TIMESTAMPTZ`).

---

### 8. `notifications`
System alerts for emergency disruptions, block approvals, and shadow opportunities.
- **`id`** (`UUID`, PK).
- **`user_id`** (`UUID`, FK $\to$ `users`).
- **`title`** & **`body`** (`VARCHAR`, `TEXT`).
- **`notification_type`** (`VARCHAR(50)`): `EMERGENCY_DISRUPTION`, `SHADOW_OPPORTUNITY`, `BLOCK_APPROVED`, `PLAN_UPDATE`.
- **`entity_type`** & **`entity_id`** (`VARCHAR`, `UUID`): Context entity.
- **`is_read`** (`BOOLEAN`).

---

### 9. `optimization_runs`
Audit and reproducibility trail of all Google OR-Tools CP-SAT runs.
- **`id`** (`UUID`, PK).
- **`run_code`** (`VARCHAR(50)`, Unique).
- **`plan_id`** (`UUID`, FK $\to$ `block_plans`).
- **`initiated_by`** (`UUID`, FK $\to$ `users`).
- **`status`** (`VARCHAR(50)`): `COMPLETED`, `RUNNING`, `FAILED`.
- **`solve_time_seconds`**, **`solver_status`**, **`objective_score`**.
- **`metrics_summary`** (`JSONB`): Comprehensive Before/After analytics payload.
- **`solver_config`** (`JSONB`): Weights and parameters used.
