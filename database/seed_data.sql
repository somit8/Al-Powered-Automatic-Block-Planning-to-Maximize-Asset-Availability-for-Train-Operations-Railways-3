-- =============================================================================
-- COMPASS Synthetic Seed Data
-- 106km Ghaziabad (GZB) - Aligarh (ALJN) HDN-1 Trunk Corridor
-- =============================================================================

-- 1. Insert Department Officers & Controllers
INSERT INTO users (id, email, full_name, designation, role, department, division, zone)
VALUES
    ('a0000000-0000-0000-0000-000000000001', 'sr_den_coord@ncr.railnet.gov.in', 'Rajesh Sharma, IRSE', 'Sr. DEN (Coordination)', 'DEPARTMENT_OFFICER', 'ENGINEERING', 'PRAYAGRAJ', 'NCR'),
    ('a0000000-0000-0000-0000-000000000002', 'sr_dste_gzb@ncr.railnet.gov.in', 'Priya Varma, IRSSE', 'Sr. DSTE (Telecom & Signals)', 'DEPARTMENT_OFFICER', 'S_AND_T', 'PRAYAGRAJ', 'NCR'),
    ('a0000000-0000-0000-0000-000000000003', 'sr_dee_trd@ncr.railnet.gov.in', 'Amitabh Mukherjee, IRSEE', 'Sr. DEE (Traction/TRD)', 'DEPARTMENT_OFFICER', 'TRACTION', 'PRAYAGRAJ', 'NCR'),
    ('a0000000-0000-0000-0000-000000000004', 'cpc_control@ncr.railnet.gov.in', 'Sanjay Gupta', 'Chief Power Controller / Dy. COM', 'CONTROLLER', 'OPERATIONS', 'PRAYAGRAJ', 'NCR')
ON CONFLICT (email) DO NOTHING;

-- 2. Insert Key Railway Sections (GZB-ALJN HDN-1 Corridor)
INSERT INTO railway_sections (id, section_code, name, from_station_code, to_station_code, track_type, start_km, end_km, length_km, max_speed_kmph, default_headway_min, ohe_elementary_section)
VALUES
    ('b0000000-0000-0000-0000-000000000001', 'SEC_GZB_MPE_UP', 'Ghaziabad to Maripat UP Main', 'GZB', 'MPE', 'UP_MAIN', 0.000, 12.400, 12.400, 130, 6, 'ES_UP_GZB_MPE'),
    ('b0000000-0000-0000-0000-000000000002', 'SEC_GZB_MPE_DN', 'Ghaziabad to Maripat DOWN Main', 'GZB', 'MPE', 'DOWN_MAIN', 0.000, 12.400, 12.400, 130, 6, 'ES_DN_GZB_MPE'),
    ('b0000000-0000-0000-0000-000000000003', 'SEC_BRKY_DER_DN', 'Dadri to Boraki DOWN Main', 'DER', 'BRKY', 'DOWN_MAIN', 19.800, 25.100, 5.300, 130, 6, 'ES_DN_DER_BRKY'),
    ('b0000000-0000-0000-0000-000000000004', 'SEC_BRKY_DER_UP', 'Dadri to Boraki UP Main', 'DER', 'BRKY', 'UP_MAIN', 19.800, 25.100, 5.300, 130, 6, 'ES_UP_DER_BRKY'),
    ('b0000000-0000-0000-0000-000000000005', 'SEC_BRKY_DER_3L', 'Dadri to Boraki 3rd Line (Freight Chord)', 'DER', 'BRKY', 'THIRD_LINE', 19.800, 25.100, 5.300, 100, 8, 'ES_3L_DER_BRKY'),
    ('b0000000-0000-0000-0000-000000000006', 'SEC_DKDE_WAIR_DN', 'Dankaur to Wair DOWN Main', 'DKDE', 'WAIR', 'DOWN_MAIN', 39.500, 49.000, 9.500, 130, 6, 'ES_DN_DKDE_WAIR'),
    ('b0000000-0000-0000-0000-000000000007', 'SEC_KRJ_SOM_UP', 'Khurja to Somna UP Main', 'KRJ', 'SOM', 'UP_MAIN', 70.300, 88.600, 18.300, 130, 6, 'ES_UP_KRJ_SOM')
ON CONFLICT (section_code) DO NOTHING;

-- 3. Insert Candidate Block Windows
INSERT INTO block_windows (id, section_id, window_date, start_time, end_time, available_duration_minutes, window_type, availability_status, primary_track, remarks)
VALUES
    ('c0000000-0000-0000-0000-000000000001', 'b0000000-0000-0000-0000-000000000003', CURRENT_DATE, CURRENT_DATE + TIME '01:30:00', CURRENT_DATE + TIME '04:30:00', 180, 'REGULAR_NIGHT', 'AVAILABLE', 'DOWN_MAIN', 'Night cyclic maintenance window behind Goods train platoon'),
    ('c0000000-0000-0000-0000-000000000002', 'b0000000-0000-0000-0000-000000000001', CURRENT_DATE, CURRENT_DATE + TIME '02:00:00', CURRENT_DATE + TIME '06:00:00', 240, 'REGULAR_NIGHT', 'AVAILABLE', 'UP_MAIN', 'GZB-MPE Major BCM Screening Corridor Window'),
    ('c0000000-0000-0000-0000-000000000003', 'b0000000-0000-0000-0000-000000000006', CURRENT_DATE, CURRENT_DATE + TIME '11:30:00', CURRENT_DATE + TIME '15:00:00', 210, 'CORRIDOR_SHADOW', 'AVAILABLE', 'DOWN_MAIN', 'Mid-day shadow corridor between Shatabdi and Rajdhani express slots')
ON CONFLICT (id) DO NOTHING;

-- 4. Insert Multi-Department Maintenance Tasks
INSERT INTO maintenance_tasks (
    id, task_code, department, section_id, title, description,
    asset_id, asset_type, start_km, end_km, track_type,
    duration_minutes, min_duration_minutes,
    criticality, safety_risk, overdue_days, gmt_accumulated, tqi_score, source_system,
    status, priority_score, priority_tier,
    requires_power_block, requires_traffic_block, requires_st_disconnection, is_shadow_eligible, co_activity_departments,
    machinery_required, speed_restriction_after_kmph, tsr_duration_hours
)
VALUES
    -- Task 1: Civil Track Tamping (DER_BRKY_DN)
    ('d0000000-0000-0000-0000-000000000001', 'TASK_ENG_001', 'ENGINEERING', 'b0000000-0000-0000-0000-000000000003',
     'DUOMATIC Continuous Track Tamping & Alignment', 'P-Way cyclic tamping for ballast consolidation',
     'TRK_DER_BRKY_DN_01', 'TRACK_PLAIN', 21.000, 24.500, 'DOWN_MAIN',
     180, 150, 'HIGH', 'MODERATE', 14, 48.20, 42.00, 'TMS',
     'PENDING', 82.00, 'P1',
     FALSE, TRUE, FALSE, TRUE, ARRAY['S_AND_T', 'TRACTION']::department_type[],
     'DUOMATIC 09-32 CSM Tamping Machine', 75, 24),

    -- Task 2: S&T Point Machine Overhaul (DER_BRKY_DN - Co-located with Task 1!)
    ('d0000000-0000-0000-0000-000000000002', 'TASK_ST_001', 'S_AND_T', 'b0000000-0000-0000-0000-000000000003',
     'Point Machine 104A Overhaul & SSDAC Sensor Head Replacement', 'Drive rod lubrication and sensor recalibration',
     'PM_DER_104A', 'POINT_MACHINE', 22.100, 22.800, 'DOWN_MAIN',
     150, 120, 'HIGH', 'HIGH', 18, NULL, NULL, 'SMMS',
     'PENDING', 75.00, 'P2',
     FALSE, TRUE, TRUE, TRUE, ARRAY['ENGINEERING', 'TRACTION']::department_type[],
     'S&T Tool Van & Testing Jigs', NULL, NULL),

    -- Task 3: Traction OHE Cantilever Adjustment (DER_BRKY_DN - Co-located with Task 1 & 2!)
    ('d0000000-0000-0000-0000-000000000003', 'TASK_TRD_001', 'TRACTION', 'b0000000-0000-0000-0000-000000000003',
     'OHE Cantilever Adjustment & Section Insulator AOH', 'Cyclic Annual Overhaul of OHE Section Insulator 22/10',
     'OHE_DER_BRKY_DN', 'OHE_CANTILEVER', 22.000, 24.000, 'DOWN_MAIN',
     150, 120, 'MEDIUM', 'MODERATE', 7, NULL, NULL, 'TDMS',
     'PENDING', 68.00, 'P2',
     TRUE, TRUE, FALSE, TRUE, ARRAY['ENGINEERING', 'S_AND_T']::department_type[],
     '8-Wheeler Diesel Tower Wagon (DETC)', NULL, NULL),

    -- Task 4: Civil BCM Deep Screening (GZB_MPE_UP)
    ('d0000000-0000-0000-0000-000000000004', 'TASK_ENG_002', 'ENGINEERING', 'b0000000-0000-0000-0000-000000000001',
     'Ballast Cleaning Machine (BCM) Deep Screening', 'Track drainage rehabilitation and geotextile laying',
     'TRK_GZB_MPE_UP_02', 'TRACK_PLAIN', 8.000, 11.200, 'UP_MAIN',
     240, 180, 'HIGH', 'HIGH', 21, 62.50, 52.00, 'TMS',
     'PENDING', 88.00, 'P1',
     TRUE, TRUE, FALSE, TRUE, ARRAY['S_AND_T', 'TRACTION']::department_type[],
     'BCM RM-80 + Dynamic Track Stabilizer (DTS)', 30, 72),

    -- Task 5: Traction OHE Power Block (GZB_MPE_UP - Bundled with Task 4!)
    ('d0000000-0000-0000-0000-000000000005', 'TASK_TRD_002', 'TRACTION', 'b0000000-0000-0000-0000-000000000001',
     'OHE Jumper Replacement & Height Stagger Check', 'Mandatory de-energization during BCM screening',
     'OHE_GZB_MPE_UP', 'OHE_CANTILEVER', 8.500, 11.000, 'UP_MAIN',
     210, 180, 'MEDIUM', 'MODERATE', 5, NULL, NULL, 'TDMS',
     'PENDING', 65.00, 'P2',
     TRUE, TRUE, FALSE, TRUE, ARRAY['ENGINEERING', 'S_AND_T']::department_type[],
     'Tower Wagon RU-402', NULL, NULL),

    -- Task 6: Emergency USFD Rail Flaw Rectification (KRJ_SOM_UP)
    ('d0000000-0000-0000-0000-000000000006', 'TASK_ENG_004', 'ENGINEERING', 'b0000000-0000-0000-0000-000000000007',
     'USFD Detected Immediate Mother Rail Flaw Cut & AT Weld Insertion', 'Urgent weld crack detected by ultrasonic squad',
     'WLD_KRJ_SOM_UP_19', 'TRACK_PLAIN', 79.000, 80.000, 'UP_MAIN',
     90, 75, 'CRITICAL', 'EXTREME', 0, 80.00, 60.00, 'USFD_SQUAD',
     'PENDING', 98.00, 'EMERGENCY',
     FALSE, TRUE, FALSE, FALSE, '{}'::department_type[],
     'Flash Butt / Alumino-Thermic Weld Gang Equipment', 30, 12)
ON CONFLICT (task_code) DO NOTHING;
