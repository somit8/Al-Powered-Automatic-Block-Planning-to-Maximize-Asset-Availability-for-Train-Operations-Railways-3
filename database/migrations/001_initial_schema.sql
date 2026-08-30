-- =============================================================================
-- COMPASS Database Schema (PostgreSQL / Supabase)
-- Coordinated Optimal Maintenance Planning & Automated Scheduling System
-- SIH 2026 Problem Statement 26027: Indian Railways Automatic Block Planning
-- =============================================================================

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- -----------------------------------------------------------------------------
-- 1. ENUM TYPES
-- -----------------------------------------------------------------------------
CREATE TYPE department_type AS ENUM (
    'ENGINEERING',   -- Civil / Permanent Way (P-Way) / Bridges
    'S_AND_T',       -- Signals & Telecommunications
    'TRACTION',      -- Traction Distribution (TRD) / OHE Electrical
    'OPERATIONS'     -- Traffic Control & Station Operations
);

CREATE TYPE track_type_enum AS ENUM (
    'UP_MAIN',
    'DOWN_MAIN',
    'THIRD_LINE',
    'LOOP_LINE',
    'YARD_LINE'
);

CREATE TYPE task_status_enum AS ENUM (
    'PENDING',
    'APPROVED',
    'SCHEDULED',
    'IN_PROGRESS',
    'COMPLETED',
    'DEFERRED',
    'REJECTED'
);

CREATE TYPE priority_tier_enum AS ENUM (
    'EMERGENCY',  -- Tier 0: Immediate line safety
    'P1',         -- Tier 1: Urgent safety critical (24-48h)
    'P2',         -- Tier 2: High cyclic/overdue maintenance
    'P3',         -- Tier 3: Medium regular maintenance
    'P4'          -- Tier 4: Routine non-critical inspection
);

CREATE TYPE window_type_enum AS ENUM (
    'REGULAR_NIGHT',     -- Standard cyclic night block (e.g. 01:00 - 05:00)
    'CORRIDOR_SHADOW',   -- Mid-day shadow window between train platoons
    'EMERGENCY_WINDOW',  -- Real-time reactive safety window
    'OPPORTUNITY_WINDOW' -- Dynamic gap created by freight/passenger regulation
);

CREATE TYPE window_availability_enum AS ENUM (
    'AVAILABLE',
    'RESERVED',
    'UTILIZED',
    'CANCELLED'
);

CREATE TYPE plan_status_enum AS ENUM (
    'DRAFT',
    'OPTIMIZED',
    'APPROVED_BY_CONTROL',
    'PUBLISHED',
    'IN_EXECUTION',
    'COMPLETED',
    'SUPERSEDED'
);

CREATE TYPE block_nature_enum AS ENUM (
    'SINGLE_DEPARTMENT',
    'JOINT_COORDINATED',
    'SHADOW_PARALLEL'
);

-- -----------------------------------------------------------------------------
-- 2. TABLE: users
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255) NOT NULL,
    designation VARCHAR(100), -- e.g., 'Sr. DEN (Coord)', 'Sr. DSTE', 'Sr. DEE (TRD)', 'Chief Controller'
    role VARCHAR(50) NOT NULL DEFAULT 'DEPARTMENT_OFFICER', -- ADMIN, CONTROLLER, DEPARTMENT_OFFICER, FIELD_ENGINEER
    department department_type NOT NULL,
    division VARCHAR(50) DEFAULT 'PRAYAGRAJ',
    zone VARCHAR(50) DEFAULT 'NCR',
    phone VARCHAR(20),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_users_department ON users(department);
CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);

-- -----------------------------------------------------------------------------
-- 3. TABLE: railway_sections
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS railway_sections (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    section_code VARCHAR(50) UNIQUE NOT NULL, -- e.g., 'SEC_GZB_MPE_UP'
    name VARCHAR(255) NOT NULL,
    from_station_code VARCHAR(10) NOT NULL,
    to_station_code VARCHAR(10) NOT NULL,
    track_type track_type_enum NOT NULL,
    start_km NUMERIC(7, 3) NOT NULL,
    end_km NUMERIC(7, 3) NOT NULL,
    length_km NUMERIC(7, 3) NOT NULL,
    max_speed_kmph INTEGER NOT NULL DEFAULT 130,
    default_headway_min INTEGER NOT NULL DEFAULT 6,
    ohe_elementary_section VARCHAR(100),
    is_electrified BOOLEAN DEFAULT TRUE,
    has_automatic_signaling BOOLEAN DEFAULT TRUE,
    division VARCHAR(50) DEFAULT 'PRAYAGRAJ',
    zone VARCHAR(50) DEFAULT 'NCR',
    coordinates JSONB, -- GeoJSON array [[lon, lat], ...]
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_sections_code ON railway_sections(section_code);
CREATE INDEX IF NOT EXISTS idx_sections_stations ON railway_sections(from_station_code, to_station_code);
CREATE INDEX IF NOT EXISTS idx_sections_track ON railway_sections(track_type);

-- -----------------------------------------------------------------------------
-- 4. TABLE: maintenance_tasks
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS maintenance_tasks (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    task_code VARCHAR(50) UNIQUE NOT NULL, -- e.g., 'TASK_ENG_2026_001'
    department department_type NOT NULL,
    section_id UUID NOT NULL REFERENCES railway_sections(id) ON DELETE RESTRICT,
    title VARCHAR(255) NOT NULL,
    description TEXT,
    
    -- Asset metadata
    asset_id VARCHAR(100) NOT NULL,
    asset_type VARCHAR(100) NOT NULL, -- 'TRACK_PLAIN', 'TURNOUT_1IN12', 'POINT_MACHINE', 'AXLE_COUNTER', 'OHE_CANTILEVER', 'ISOLATOR'
    start_km NUMERIC(7, 3) NOT NULL,
    end_km NUMERIC(7, 3) NOT NULL,
    track_type track_type_enum NOT NULL,
    
    -- Timing requirements (minutes)
    duration_minutes INTEGER NOT NULL,
    min_duration_minutes INTEGER NOT NULL,
    earliest_start_time TIMESTAMPTZ,
    latest_finish_time TIMESTAMPTZ,
    
    -- Condition & Prioritization Drivers
    criticality VARCHAR(50) DEFAULT 'HIGH', -- 'CRITICAL', 'HIGH', 'MEDIUM', 'LOW'
    safety_risk VARCHAR(50) DEFAULT 'MODERATE', -- 'EXTREME', 'HIGH', 'MODERATE', 'LOW'
    overdue_days INTEGER DEFAULT 0,
    gmt_accumulated NUMERIC(8, 2), -- Gross Million Tonnes
    tqi_score NUMERIC(5, 2),       -- Track Quality Index
    source_system VARCHAR(50) DEFAULT 'TMS_SMMS', -- 'TMS', 'SMMS', 'TDMS', 'USFD_SQUAD', 'MANUAL_ENTRY'
    
    -- Calculated Output
    status task_status_enum NOT NULL DEFAULT 'PENDING',
    priority_score NUMERIC(5, 2) NOT NULL DEFAULT 50.0,
    priority_tier priority_tier_tier NOT NULL DEFAULT 'P2',
    priority_explanation TEXT,
    
    -- Coordination & Resource Flags
    requires_power_block BOOLEAN NOT NULL DEFAULT FALSE,
    requires_traffic_block BOOLEAN NOT NULL DEFAULT TRUE,
    requires_st_disconnection BOOLEAN NOT NULL DEFAULT FALSE,
    is_shadow_eligible BOOLEAN NOT NULL DEFAULT TRUE,
    co_activity_departments department_type[] DEFAULT '{}',
    
    -- Machinery & Post-Block Conditions
    machinery_required VARCHAR(255),
    speed_restriction_after_kmph INTEGER,
    tsr_duration_hours INTEGER,
    
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_tasks_dept ON maintenance_tasks(department);
CREATE INDEX IF NOT EXISTS idx_tasks_section ON maintenance_tasks(section_id);
CREATE INDEX IF NOT EXISTS idx_tasks_status ON maintenance_tasks(status);
CREATE INDEX IF NOT EXISTS idx_tasks_priority ON maintenance_tasks(priority_score DESC, priority_tier);
CREATE INDEX IF NOT EXISTS idx_tasks_shadow ON maintenance_tasks(is_shadow_eligible, section_id);

-- -----------------------------------------------------------------------------
-- 5. TABLE: block_windows
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS block_windows (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    section_id UUID NOT NULL REFERENCES railway_sections(id) ON DELETE RESTRICT,
    window_date DATE NOT NULL,
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ NOT NULL,
    available_duration_minutes INTEGER NOT NULL,
    window_type window_type_enum NOT NULL DEFAULT 'REGULAR_NIGHT',
    availability_status window_availability_enum NOT NULL DEFAULT 'AVAILABLE',
    primary_track track_type_enum NOT NULL,
    remarks TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_window_times CHECK (end_time > start_time)
);

CREATE INDEX IF NOT EXISTS idx_windows_section_date ON block_windows(section_id, window_date);
CREATE INDEX IF NOT EXISTS idx_windows_status ON block_windows(availability_status);

-- -----------------------------------------------------------------------------
-- 6. TABLE: block_plans
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS block_plans (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    plan_code VARCHAR(50) UNIQUE NOT NULL, -- e.g., 'PLAN_GZB_ALJN_2026_08_30'
    plan_date DATE NOT NULL,
    status plan_status_enum NOT NULL DEFAULT 'DRAFT',
    
    -- Plan-wide KPIs
    total_blocks INTEGER NOT NULL DEFAULT 0,
    total_duration_minutes INTEGER NOT NULL DEFAULT 0,
    hours_saved_by_bundling NUMERIC(6, 2) NOT NULL DEFAULT 0.0,
    coordination_ratio_pct NUMERIC(5, 2) NOT NULL DEFAULT 0.0,
    punctuality_impact_pct NUMERIC(5, 2) NOT NULL DEFAULT 100.0,
    trains_regulated_count INTEGER NOT NULL DEFAULT 0,
    total_train_delay_minutes INTEGER NOT NULL DEFAULT 0,
    
    created_by UUID REFERENCES users(id) ON DELETE SET NULL,
    approved_by UUID REFERENCES users(id) ON DELETE SET NULL,
    approval_timestamp TIMESTAMPTZ,
    approval_notes TEXT,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_plans_date ON block_plans(plan_date);
CREATE INDEX IF NOT EXISTS idx_plans_status ON block_plans(status);

-- -----------------------------------------------------------------------------
-- 7. TABLE: plan_assignments
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS plan_assignments (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    plan_id UUID NOT NULL REFERENCES block_plans(id) ON DELETE CASCADE,
    block_window_id UUID REFERENCES block_windows(id) ON DELETE SET NULL,
    section_id UUID NOT NULL REFERENCES railway_sections(id) ON DELETE RESTRICT,
    track_type track_type_enum NOT NULL,
    
    start_time TIMESTAMPTZ NOT NULL,
    end_time TIMESTAMPTZ NOT NULL,
    duration_minutes INTEGER NOT NULL,
    
    block_nature block_nature_enum NOT NULL DEFAULT 'SINGLE_DEPARTMENT',
    primary_department department_type NOT NULL,
    
    -- Active safety isolations
    power_block_active BOOLEAN NOT NULL DEFAULT FALSE,
    traffic_block_active BOOLEAN NOT NULL DEFAULT TRUE,
    st_disconnection_active BOOLEAN NOT NULL DEFAULT FALSE,
    
    machinery_deployed TEXT[] DEFAULT '{}',
    caution_speed_kmph INTEGER,
    tsr_duration_hours INTEGER,
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT chk_assignment_times CHECK (end_time > start_time)
);

CREATE INDEX IF NOT EXISTS idx_assignments_plan ON plan_assignments(plan_id);
CREATE INDEX IF NOT EXISTS idx_assignments_section ON plan_assignments(section_id);

-- -----------------------------------------------------------------------------
-- 8. TABLE: plan_assignment_tasks (M2M join table for Joint Blocks)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS plan_assignment_tasks (
    assignment_id UUID NOT NULL REFERENCES plan_assignments(id) ON DELETE CASCADE,
    task_id UUID NOT NULL REFERENCES maintenance_tasks(id) ON DELETE CASCADE,
    is_primary_task BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    PRIMARY KEY (assignment_id, task_id)
);

-- -----------------------------------------------------------------------------
-- 9. TABLE: messages (Cross-Department Coordination Channel)
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS messages (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    sender_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    department department_type NOT NULL,
    plan_id UUID REFERENCES block_plans(id) ON DELETE SET NULL,
    assignment_id UUID REFERENCES plan_assignments(id) ON DELETE SET NULL,
    message_text TEXT NOT NULL,
    read_status BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_messages_plan ON messages(plan_id);
CREATE INDEX IF NOT EXISTS idx_messages_dept ON messages(department);
CREATE INDEX IF NOT EXISTS idx_messages_unread ON messages(read_status) WHERE read_status = FALSE;

-- -----------------------------------------------------------------------------
-- 10. TABLE: notifications
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS notifications (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) NOT NULL,
    body TEXT NOT NULL,
    notification_type VARCHAR(50) NOT NULL DEFAULT 'PLAN_UPDATE', -- 'EMERGENCY_DISRUPTION', 'SHADOW_OPPORTUNITY', 'BLOCK_APPROVED', 'PLAN_UPDATE'
    entity_type VARCHAR(50), -- 'TASK', 'PLAN', 'ASSIGNMENT', 'MESSAGE'
    entity_id UUID,
    is_read BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id, is_read);

-- -----------------------------------------------------------------------------
-- 11. TABLE: optimization_runs
-- -----------------------------------------------------------------------------
CREATE TABLE IF NOT EXISTS optimization_runs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    run_code VARCHAR(50) UNIQUE NOT NULL, -- e.g., 'OPT_RUN_20260830_143000'
    plan_id UUID REFERENCES block_plans(id) ON DELETE SET NULL,
    initiated_by UUID REFERENCES users(id) ON DELETE SET NULL,
    status VARCHAR(50) NOT NULL DEFAULT 'COMPLETED', -- 'RUNNING', 'COMPLETED', 'FAILED', 'INFEASIBLE'
    
    input_task_count INTEGER NOT NULL DEFAULT 0,
    scheduled_task_count INTEGER NOT NULL DEFAULT 0,
    unscheduled_task_count INTEGER NOT NULL DEFAULT 0,
    
    solve_time_seconds NUMERIC(6, 3) NOT NULL DEFAULT 0.000,
    solver_status VARCHAR(50) NOT NULL DEFAULT 'OPTIMAL',
    solver_log TEXT,
    objective_score NUMERIC(12, 2),
    
    metrics_summary JSONB NOT NULL DEFAULT '{}'::jsonb,
    solver_config JSONB NOT NULL DEFAULT '{}'::jsonb,
    
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_opt_runs_code ON optimization_runs(run_code);
CREATE INDEX IF NOT EXISTS idx_opt_runs_status ON optimization_runs(status);
