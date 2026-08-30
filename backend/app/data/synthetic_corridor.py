"""
COMPASS Synthetic Indian Railways Corridor Dataset
Realistic simulation of a 106km High-Density Network (HDN-1) Trunk Route:
Ghaziabad Jn (GZB) — Khurja Jn (KRJ) — Aligarh Jn (ALJN)
"""

from typing import List, Dict
from ..models.schemas import (
    Station, TrackSection, TrackType, TrainSchedule, TrainType,
    Direction, MaintenanceRequest, Department, UrgencyLevel
)

def get_synthetic_stations() -> List[Station]:
    return [
        Station(
            code="GZB", name="Ghaziabad Junction", km=0.0,
            num_loop_lines=4, has_ohe_depot=True, has_pway_depot=True, has_tss=True,
            latitude=28.6678, longitude=77.4287
        ),
        Station(
            code="MPE", name="Maripat", km=12.4,
            num_loop_lines=2, has_ohe_depot=False, has_pway_depot=False, has_tss=False,
            latitude=28.5830, longitude=77.5140
        ),
        Station(
            code="DER", name="Dadri Junction (DFCCIL Chord)", km=19.8,
            num_loop_lines=4, has_ohe_depot=True, has_pway_depot=True, has_tss=True,
            latitude=28.5480, longitude=77.5620
        ),
        Station(
            code="BRKY", name="Boraki", km=25.1,
            num_loop_lines=2, has_ohe_depot=False, has_pway_depot=False, has_tss=False,
            latitude=28.5020, longitude=77.6010
        ),
        Station(
            code="AJR", name="Ajaibpur", km=30.2,
            num_loop_lines=2, has_ohe_depot=False, has_pway_depot=False, has_tss=False,
            latitude=28.4610, longitude=77.6390
        ),
        Station(
            code="DKDE", name="Dankaur", km=39.5,
            num_loop_lines=3, has_ohe_depot=False, has_pway_depot=True, has_tss=False,
            latitude=28.3690, longitude=77.7020
        ),
        Station(
            code="WAIR", name="Wair", km=49.0,
            num_loop_lines=2, has_ohe_depot=False, has_pway_depot=False, has_tss=False,
            latitude=28.2910, longitude=77.7550
        ),
        Station(
            code="CHL", name="Chola", km=56.7,
            num_loop_lines=2, has_ohe_depot=False, has_pway_depot=False, has_tss=False,
            latitude=28.2320, longitude=77.8010
        ),
        Station(
            code="KRJ", name="Khurja Junction", km=70.3,
            num_loop_lines=5, has_ohe_depot=True, has_pway_depot=True, has_tss=True,
            latitude=28.1880, longitude=77.8890
        ),
        Station(
            code="SOM", name="Somna", km=88.6,
            num_loop_lines=2, has_ohe_depot=False, has_pway_depot=False, has_tss=False,
            latitude=28.0210, longitude=77.9620
        ),
        Station(
            code="ALJN", name="Aligarh Junction", km=106.0,
            num_loop_lines=6, has_ohe_depot=True, has_pway_depot=True, has_tss=True,
            latitude=27.8974, longitude=78.0880
        ),
    ]


def get_synthetic_sections() -> List[TrackSection]:
    stations = get_synthetic_stations()
    sections = []
    
    for i in range(len(stations) - 1):
        s_from = stations[i]
        s_to = stations[i+1]
        length = round(s_to.km - s_from.km, 2)
        
        # UP MAIN (Direction: Aligarh -> Ghaziabad)
        sections.append(TrackSection(
            section_id=f"SEC_{s_from.code}_{s_to.code}_UP",
            from_station=s_from.code,
            to_station=s_to.code,
            track_type=TrackType.UP_MAIN,
            start_km=s_from.km,
            end_km=s_to.km,
            length_km=length,
            max_speed_kmph=130,
            default_headway_min=6,
            ohe_elementary_section=f"ES_UP_{s_from.code}_{s_to.code}",
            coordinates=[[s_from.longitude, s_from.latitude], [s_to.longitude, s_to.latitude]]
        ))
        
        # DOWN MAIN (Direction: Ghaziabad -> Aligarh)
        sections.append(TrackSection(
            section_id=f"SEC_{s_from.code}_{s_to.code}_DN",
            from_station=s_from.code,
            to_station=s_to.code,
            track_type=TrackType.DOWN_MAIN,
            start_km=s_from.km,
            end_km=s_to.km,
            length_km=length,
            max_speed_kmph=130,
            default_headway_min=6,
            ohe_elementary_section=f"ES_DN_{s_from.code}_{s_to.code}",
            coordinates=[[s_from.longitude, s_from.latitude], [s_to.longitude, s_to.latitude]]
        ))
        
        # THIRD LINE (Freight & Overtake Chord between Dadri & Khurja)
        if s_from.km >= 19.8 and s_to.km <= 70.3:
            sections.append(TrackSection(
                section_id=f"SEC_{s_from.code}_{s_to.code}_3L",
                from_station=s_from.code,
                to_station=s_to.code,
                track_type=TrackType.THIRD_LINE,
                start_km=s_from.km,
                end_km=s_to.km,
                length_km=length,
                max_speed_kmph=100,
                default_headway_min=8,
                ohe_elementary_section=f"ES_3L_{s_from.code}_{s_to.code}",
                coordinates=[[s_from.longitude + 0.001, s_from.latitude + 0.001], [s_to.longitude + 0.001, s_to.latitude + 0.001]]
            ))
            
    return sections


def get_synthetic_trains() -> List[TrainSchedule]:
    trains = []
    
    def build_schedule(train_no: str, name: str, ttype: TrainType, direction: Direction,
                       prio: int, start_min: int, speed_kmph: int, penalty: int) -> TrainSchedule:
        stations = get_synthetic_stations()
        st_order = stations if direction == Direction.DOWN else list(reversed(stations))
        sec_times = {}
        curr_time = start_min
        
        for i in range(len(st_order) - 1):
            s_curr = st_order[i]
            s_next = st_order[i+1]
            dist = abs(s_next.km - s_curr.km)
            travel_min = max(3, int(round((dist / speed_kmph) * 60)))
            
            from_code = min(s_curr.code, s_next.code)
            to_code = max(s_curr.code, s_next.code)
            dir_tag = "DN" if direction == Direction.DOWN else "UP"
            sec_id = f"SEC_{from_code}_{to_code}_{dir_tag}"
            
            sec_times[sec_id] = {
                "entry": curr_time,
                "exit": curr_time + travel_min
            }
            curr_time += travel_min
            
        return TrainSchedule(
            train_no=train_no,
            train_name=name,
            train_type=ttype,
            direction=direction,
            priority_score=prio,
            departure_time_min=start_min,
            scheduled_section_times=sec_times,
            delay_penalty_per_min=penalty,
            can_divert_to_third_line=True
        )

    # 1. Premium High-Speed (Vande Bharat & Rajdhani)
    trains.append(build_schedule("22436", "Vande Bharat Express (NDLS-BSB)", TrainType.VANDE_BHARAT, Direction.DOWN, 1, 370, 130, 2000)) # 06:10
    trains.append(build_schedule("22435", "Vande Bharat Express (BSB-NDLS)", TrainType.VANDE_BHARAT, Direction.UP, 1, 1320, 130, 2000)) # 22:00
    trains.append(build_schedule("12302", "Howrah Rajdhani Express", TrainType.RAJDHANI_SHATABDI, Direction.DOWN, 2, 1015, 125, 1500)) # 16:55
    trains.append(build_schedule("12301", "Howrah Rajdhani (UP)", TrainType.RAJDHANI_SHATABDI, Direction.UP, 2, 570, 125, 1500)) # 09:30
    trains.append(build_schedule("12424", "Dibrugarh Rajdhani", TrainType.RAJDHANI_SHATABDI, Direction.DOWN, 2, 980, 125, 1500)) # 16:20
    trains.append(build_schedule("12423", "Dibrugarh Rajdhani (UP)", TrainType.RAJDHANI_SHATABDI, Direction.UP, 2, 610, 125, 1500)) # 10:10

    # 2. Superfast / Mail Express
    trains.append(build_schedule("12560", "Shiv Ganga Express", TrainType.SUPERFAST_MAIL, Direction.DOWN, 3, 1205, 110, 800)) # 20:05
    trains.append(build_schedule("12559", "Shiv Ganga Express (UP)", TrainType.SUPERFAST_MAIL, Direction.UP, 3, 440, 110, 800)) # 07:20
    trains.append(build_schedule("12418", "Prayagraj Express", TrainType.SUPERFAST_MAIL, Direction.DOWN, 3, 1330, 110, 800)) # 22:10
    trains.append(build_schedule("12417", "Prayagraj Express (UP)", TrainType.SUPERFAST_MAIL, Direction.UP, 3, 380, 110, 800)) # 06:20
    trains.append(build_schedule("12394", "Sampoorna Kranti Express", TrainType.SUPERFAST_MAIL, Direction.DOWN, 3, 1050, 110, 800)) # 17:30
    trains.append(build_schedule("12393", "Sampoorna Kranti (UP)", TrainType.SUPERFAST_MAIL, Direction.UP, 3, 470, 110, 800)) # 07:50
    trains.append(build_schedule("12802", "Purushottam Express", TrainType.SUPERFAST_MAIL, Direction.DOWN, 4, 1360, 105, 700)) # 22:40
    trains.append(build_schedule("12801", "Purushottam Express (UP)", TrainType.SUPERFAST_MAIL, Direction.UP, 4, 260, 105, 700)) # 04:20
    trains.append(build_schedule("12276", "Prayagraj Humsafar", TrainType.SUPERFAST_MAIL, Direction.DOWN, 3, 1350, 110, 800)) # 22:30

    # 3. Passenger / Suburban MEMU
    trains.append(build_schedule("64102", "Aligarh-Ghaziabad MEMU", TrainType.PASSENGER_MEMU, Direction.UP, 5, 330, 75, 400)) # 05:30
    trains.append(build_schedule("64104", "New Delhi-Aligarh MEMU", TrainType.PASSENGER_MEMU, Direction.DOWN, 5, 390, 75, 400)) # 06:30
    trains.append(build_schedule("64106", "Ghaziabad-Aligarh MEMU", TrainType.PASSENGER_MEMU, Direction.DOWN, 5, 540, 75, 400)) # 09:00
    trains.append(build_schedule("64108", "Aligarh-New Delhi MEMU", TrainType.PASSENGER_MEMU, Direction.UP, 5, 870, 75, 400)) # 14:30
    trains.append(build_schedule("64110", "Old Delhi-Aligarh MEMU", TrainType.PASSENGER_MEMU, Direction.DOWN, 5, 1080, 75, 400)) # 18:00
    trains.append(build_schedule("64112", "Aligarh-Ghaziabad MEMU (Eve)", TrainType.PASSENGER_MEMU, Direction.UP, 5, 1110, 75, 400)) # 18:30

    # 4. Freight Container & Bulk Goods
    trains.append(build_schedule("CONRAJ-01", "CONCOR Dadri-JNPT Container Express", TrainType.FREIGHT_CONTAINER, Direction.DOWN, 6, 120, 80, 200)) # 02:00
    trains.append(build_schedule("CONRAJ-02", "JNPT-Dadri Freight Return", TrainType.FREIGHT_CONTAINER, Direction.UP, 6, 200, 80, 200)) # 03:20
    trains.append(build_schedule("BOXNHL-11", "Coal Rake (Chandausi to Dadri NTPC)", TrainType.FREIGHT_BULK, Direction.UP, 7, 720, 65, 150)) # 12:00
    trains.append(build_schedule("BOXNHL-12", "Empty Rake Return to Coalfields", TrainType.FREIGHT_BULK, Direction.DOWN, 7, 780, 70, 150)) # 13:00
    trains.append(build_schedule("BTPN-01", "POL Tanker Special (Mathura Ref)", TrainType.FREIGHT_BULK, Direction.UP, 6, 840, 65, 200)) # 14:00
    trains.append(build_schedule("CONRAJ-03", "Khurja-Tughlakabad Freight", TrainType.FREIGHT_CONTAINER, Direction.UP, 6, 920, 80, 200)) # 15:20

    return trains


def get_synthetic_maintenance_requests() -> List[MaintenanceRequest]:
    return [
        # --- BUNDLE OPPORTUNITY 1: Section DER_BRKY_DN (Dadri to Boraki Down Line) ---
        MaintenanceRequest(
            request_id="REQ_ENG_001",
            department=Department.ENGINEERING,
            title="DUOMATIC Continuous Track Tamping & Alignment",
            asset_id="TRK_DER_BRKY_DN_01",
            asset_name="Track KM 21.0 to 24.5 Down Main",
            section_id="SEC_BRKY_DER_DN",
            track_type=TrackType.DOWN_MAIN,
            start_km=21.0,
            end_km=24.5,
            required_duration_min=180,
            min_duration_min=150,
            earliest_start_min=60,   # 01:00
            latest_finish_min=480,  # 08:00
            urgency_level=UrgencyLevel.HIGH,
            degradation_score=78.5,
            tqi_score=42.0,
            gmt_accumulated=48.2,
            calculated_priority=82.0,
            priority_reasoning="High track irregularity index (TQI=42.0); requires urgent tamping before monsoon speed restrictions.",
            requires_power_block=False,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=False,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ST, Department.TRD],
            machinery="DUOMATIC 09-32 CSM Tamping Machine",
            speed_restriction_after_kmph=75,
            tsr_duration_hours=24
        ),
        MaintenanceRequest(
            request_id="REQ_ST_001",
            department=Department.ST,
            title="Point Machine Overhaul & Digital Axle Counter Head Replacement",
            asset_id="PM_DER_104A",
            asset_name="Point Machine 104A & SSDAC Track Sensor",
            section_id="SEC_BRKY_DER_DN",
            track_type=TrackType.DOWN_MAIN,
            start_km=22.1,
            end_km=22.8,
            required_duration_min=150,
            min_duration_min=120,
            earliest_start_min=60,
            latest_finish_min=480,
            urgency_level=UrgencyLevel.HIGH,
            degradation_score=72.0,
            calculated_priority=75.0,
            priority_reasoning="Intermittent track circuit drop reported during hot weather; sensor head adjustment overdue.",
            requires_power_block=False,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=True,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ENGINEERING, Department.TRD],
            machinery="S&T Tool Van & Testing Jigs"
        ),
        MaintenanceRequest(
            request_id="REQ_TRD_001",
            department=Department.TRD,
            title="OHE Cantilever Adjustment & Section Insulator Annual Overhaul",
            asset_id="OHE_DER_BRKY_DN",
            asset_name="OHE Catenary/Contact Mast 22/10 to 24/02",
            section_id="SEC_BRKY_DER_DN",
            track_type=TrackType.DOWN_MAIN,
            start_km=22.0,
            end_km=24.0,
            required_duration_min=150,
            min_duration_min=120,
            earliest_start_min=60,
            latest_finish_min=480,
            urgency_level=UrgencyLevel.MEDIUM,
            degradation_score=64.0,
            calculated_priority=68.0,
            priority_reasoning="Cyclic Annual Overhaul (AOH) of OHE section insulator; contact wire wear approaching threshold.",
            requires_power_block=True,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=False,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ENGINEERING, Department.ST],
            machinery="8-Wheeler Diesel Tower Wagon (DETC)"
        ),

        # --- BUNDLE OPPORTUNITY 2: Section GZB_MPE_UP (Ghaziabad to Maripat UP Line) ---
        MaintenanceRequest(
            request_id="REQ_ENG_002",
            department=Department.ENGINEERING,
            title="Ballast Cleaning Machine (BCM) Deep Screening & Geotextile Laying",
            asset_id="TRK_GZB_MPE_UP_02",
            asset_name="Track KM 8.0 to 11.2 UP Main",
            section_id="SEC_GZB_MPE_UP",
            track_type=TrackType.UP_MAIN,
            start_km=8.0,
            end_km=11.2,
            required_duration_min=240,
            min_duration_min=180,
            earliest_start_min=60,   # Night corridor 01:00 to 07:00
            latest_finish_min=480,
            urgency_level=UrgencyLevel.HIGH,
            degradation_score=84.0,
            tqi_score=52.0,
            gmt_accumulated=62.5,
            calculated_priority=88.0,
            priority_reasoning="Caked ballast causing poor drainage and track pumping under heavy freight loads.",
            requires_power_block=True,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=False,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ST, Department.TRD],
            machinery="BCM RM-80 + Dynamic Track Stabilizer (DTS)",
            speed_restriction_after_kmph=30,
            tsr_duration_hours=72
        ),
        MaintenanceRequest(
            request_id="REQ_TRD_002",
            department=Department.TRD,
            title="OHE Power Block for Jumper Replacement & Height Stagger Check",
            asset_id="OHE_GZB_MPE_UP",
            asset_name="OHE Sector GZB/UP-1 to MPE/UP-3",
            section_id="SEC_GZB_MPE_UP",
            track_type=TrackType.UP_MAIN,
            start_km=8.5,
            end_km=11.0,
            required_duration_min=210,
            min_duration_min=180,
            earliest_start_min=60,
            latest_finish_min=480,
            urgency_level=UrgencyLevel.MEDIUM,
            degradation_score=58.0,
            calculated_priority=65.0,
            priority_reasoning="Mandatory OHE isolation required during BCM deep screening; opportune joint power block.",
            requires_power_block=True,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=False,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ENGINEERING, Department.ST],
            machinery="Tower Wagon RU-402"
        ),
        MaintenanceRequest(
            request_id="REQ_ST_002",
            department=Department.ST,
            title="GZB-MPE Block Signal Cable Meggering & Glued Joint Insulation Test",
            asset_id="SIG_GZB_MPE_UP",
            asset_name="Signal Auto Block S-10 & Glued Insulated Rail Joint",
            section_id="SEC_GZB_MPE_UP",
            track_type=TrackType.UP_MAIN,
            start_km=9.2,
            end_km=10.5,
            required_duration_min=180,
            min_duration_min=120,
            earliest_start_min=60,
            latest_finish_min=480,
            urgency_level=UrgencyLevel.MEDIUM,
            degradation_score=50.0,
            calculated_priority=60.0,
            priority_reasoning="Cable insulation degradation detected during routine megger test; safe to rectify during BCM block.",
            requires_power_block=False,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=True,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ENGINEERING, Department.TRD],
            machinery="Portable Megger & Signal Testing Kit"
        ),

        # --- BUNDLE OPPORTUNITY 3: Section DKDE_WAIR_DN (Dankaur to Wair Down Line) ---
        MaintenanceRequest(
            request_id="REQ_ENG_003",
            department=Department.ENGINEERING,
            title="Thick Web Switch (TWS) & Turnout 1-in-12 Renewal",
            asset_id="PNT_DKDE_DN_04",
            asset_name="Turnout Point 108 Down Line Dankaur Yard Exit",
            section_id="SEC_DKDE_WAIR_DN",
            track_type=TrackType.DOWN_MAIN,
            start_km=40.2,
            end_km=41.5,
            required_duration_min=210,
            min_duration_min=180,
            earliest_start_min=660,   # Mid-day shadow window 11:00 AM to 16:30 PM
            latest_finish_min=1000,
            urgency_level=UrgencyLevel.HIGH,
            degradation_score=80.0,
            tqi_score=48.0,
            gmt_accumulated=55.0,
            calculated_priority=84.0,
            priority_reasoning="Tongue rail head chipping exceeded 3mm permissible safety limit under Rajdhani route standards.",
            requires_power_block=False,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=True,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ST, Department.TRD],
            machinery="T-28 Point Laying Crane Machine",
            speed_restriction_after_kmph=45,
            tsr_duration_hours=48
        ),
        MaintenanceRequest(
            request_id="REQ_ST_003",
            department=Department.ST,
            title="Electronic Interlocking (EI) Drive Relay & Point Motor Integration",
            asset_id="EI_DKDE_P108",
            asset_name="Hitachi EI Interface Rack Point 108",
            section_id="SEC_DKDE_WAIR_DN",
            track_type=TrackType.DOWN_MAIN,
            start_km=40.2,
            end_km=41.5,
            required_duration_min=180,
            min_duration_min=150,
            earliest_start_min=660,
            latest_finish_min=1000,
            urgency_level=UrgencyLevel.HIGH,
            degradation_score=75.0,
            calculated_priority=78.0,
            priority_reasoning="Must integrate new Point Machine detection relays directly during P-Way TWS renewal.",
            requires_power_block=False,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=True,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ENGINEERING, Department.TRD],
            machinery="EI Diagnostic Terminal"
        ),

        # --- ISOLATED CRITICAL REPAIRS (Section KRJ_SOM_UP) ---
        MaintenanceRequest(
            request_id="REQ_ENG_004",
            department=Department.ENGINEERING,
            title="USFD Detected Weld Flaw Cut & New Rail Inserter Welding (AT Weld)",
            asset_id="WLD_KRJ_SOM_UP_19",
            asset_name="Thermit Weld Defect at KM 79.4 UP Line",
            section_id="SEC_KRJ_SOM_UP",
            track_type=TrackType.UP_MAIN,
            start_km=79.0,
            end_km=80.0,
            required_duration_min=90,
            min_duration_min=75,
            earliest_start_min=60,
            latest_finish_min=420,
            urgency_level=UrgencyLevel.EMERGENCY,
            degradation_score=95.0,
            calculated_priority=98.0,
            priority_reasoning="IMMEDIATE ATTENTION: IMR (Immediate Mother Rail defect) identified by ultrasonic testing squad.",
            requires_power_block=False,
            requires_traffic_block=True,
            requires_s_and_t_disconnection=False,
            is_shadow_eligible=False,
            co_activity_allowed=[],
            machinery="Flash Butt Welding / Alumino-Thermic Weld Gang Equipment",
            speed_restriction_after_kmph=30,
            tsr_duration_hours=12
        ),
        MaintenanceRequest(
            request_id="REQ_TRD_003",
            department=Department.TRD,
            title="TSS Transformer Feed Bus Isolation & Lightning Arrester Inspection",
            asset_id="TSS_KRJ_01",
            asset_name="Khurja 220kV/25kV Traction Substation Feed Crossover",
            section_id="SEC_KRJ_SOM_UP",
            track_type=TrackType.UP_MAIN,
            start_km=70.3,
            end_km=72.0,
            required_duration_min=120,
            min_duration_min=90,
            earliest_start_min=120,
            latest_finish_min=480,
            urgency_level=UrgencyLevel.MEDIUM,
            degradation_score=60.0,
            calculated_priority=62.0,
            priority_reasoning="Routine seasonal lightning arrester breakdown resistance test at substation feeder boundary.",
            requires_power_block=True,
            requires_traffic_block=False,
            requires_s_and_t_disconnection=False,
            is_shadow_eligible=True,
            co_activity_allowed=[Department.ENGINEERING, Department.ST],
            machinery="TSS Maintenance Van"
        )
    ]
