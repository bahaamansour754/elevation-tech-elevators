import math


def solve_elevator_design(raw: dict) -> dict:
    """
    محرك الحسابات الهندسية وحل التعارضات - شركة إيليفيشن تك للمصاعد (الرياض)
    يطبق معايير EN 81-20 / EN 81-21 / ISO 7465 مع الربط المباشر بدون ترحيل (Zero Shift).
    """
    sw_nom = int(raw.get("shaft_w", 1800))
    sd_nom = int(raw.get("shaft_d", 2000))
    shaft_mat = str(raw.get("shaft_mat", "Concrete"))
    is_steel = "Steel" in shaft_mat or "حديد" in shaft_mat

    plumb_tol = 10 if is_steel else 50
    sw_net = sw_nom - plumb_tol
    sd_net = sd_nom - plumb_tol

    load_kg = int(raw.get("load_kg", 630))
    persons = max(1, int(round(load_kg / 75.0)))
    speed = str(raw.get("speed", "1.0 m/s"))
    drive_sys = str(raw.get("drive_sys", "MRL Gearless (2:1)"))
    is_hydro = "Hydro" in drive_sys or "هيدروليك" in drive_sys
    roping_ratio = 1 if "1:1" in drive_sys else 2

    stops = int(raw.get("stops", 4))
    travel_mm = int(raw.get("travel_mm", 9600))
    pit_mm = int(raw.get("pit_mm", 1200))
    oh_mm = int(raw.get("oh_mm", 3600))
    ffl_mm = int(raw.get("ffl_mm", 70))
    total_h = pit_mm + travel_mm + oh_mm

    door_type = str(raw.get("door_type", "Center 2-Panel"))
    is_telescopic = "Telescopic" in door_type or "تلسكوبي" in door_type
    is_semiauto = "Semi" in door_type or "نصف" in door_type
    open_dir = str(raw.get("open_dir", "Center"))
    dop_w = int(raw.get("door_w", 900))
    dop_h = int(raw.get("door_h", 2050))
    architrave_w = int(raw.get("architrave_w", 80))
    entrance_cfg = str(raw.get("entrance_cfg", "Single (Front)"))
    is_180 = "180" in entrance_cfg
    "is_90": "90" in str(raw.get("entrance_cfg", "")),
    is_90 = "90" in entrance_cfg

    rough_w = dop_w + (120 if is_semiauto else 160)
    rough_h = dop_h + ffl_mm + 100

    front_clear = 150 if is_semiauto else (295 if is_telescopic else 250)
    rear_clear = front_clear if is_180 else 160

    cwt_pos = str(raw.get("cwt_pos", "Left"))
    if is_180 and cwt_pos == "Rear":
        cwt_pos = "Left"
    is_cwt_rear = cwt_pos == "Rear"
    is_cwt_right = cwt_pos == "Right"

    cwt_filler = str(raw.get("cwt_filler", "Cast Iron"))
    cwt_thick = 115 if ("Iron" in cwt_filler or "زهر" in cwt_filler) else 150
    cwt_zone_w = 0 if is_cwt_rear else (45 + cwt_thick + 65)
    cwt_zone_d = (45 + cwt_thick + 65) if is_cwt_rear else 0

    wall_tk = 35
    rail_zone_each = 135
    safety_gap = 50

    max_cw_by_shaft = sw_net - cwt_zone_w - (2 * rail_zone_each) - (2 * wall_tk)
    max_cd_by_shaft = sd_net - front_clear - rear_clear - cwt_zone_d - (2 * wall_tk)

    user_cw = int(raw.get("car_w", 0))
    user_cd = int(raw.get("car_d", 0))
    car_h = int(raw.get("car_h", 2200))

    cw = user_cw if user_cw > 0 else max(700, (max_cw_by_shaft // 10) * 10)
    cd = user_cd if user_cd > 0 else max(800, (max_cd_by_shaft // 10) * 10)

    car_outer_w = cw + 2 * wall_tk
    car_outer_d = cd + 2 * wall_tk
    car_area_m2 = round((cw * cd) / 1_000_000.0, 2)

    # Snapping Coordinates (0,0 = Bottom-Left Inner Nominal Shaft)
    # 1. CWT X/Y Zone
    if is_cwt_rear:
        cwt_dbg = max(550, min(950, int(round((cw * 0.65) / 10.0) * 10)))
        cwt_x1 = (sw_nom - cwt_dbg) / 2.0
        cwt_x2 = cwt_x1 + cwt_dbg
        cwt_y2 = sd_nom - (plumb_tol / 2.0) - 45
        cwt_y1 = cwt_y2 - cwt_thick
    elif is_cwt_right:
        cwt_x2 = sw_nom - (plumb_tol / 2.0) - 45
        cwt_x1 = cwt_x2 - cwt_thick
        cwt_dbg = max(550, min(950, int(round((cd * 0.55) / 10.0) * 10)))
    else:
        cwt_x1 = (plumb_tol / 2.0) + 45
        cwt_x2 = cwt_x1 + cwt_thick
        cwt_dbg = max(550, min(950, int(round((cd * 0.55) / 10.0) * 10)))

    # 2. Car Center X (Auto-Offset to prevent collision with CWT)
    car_cx = sw_nom / 2.0
    if not is_cwt_rear:
        if not is_cwt_right:
            min_car_cx = cwt_x2 + safety_gap + 65 + (car_outer_w / 2.0)
            if car_cx < min_car_cx:
                car_cx = min_car_cx
        else:
            max_car_cx = cwt_x1 - safety_gap - 65 - (car_outer_w / 2.0)
            if car_cx > max_car_cx:
                car_cx = max_car_cx

    car_cx = round(car_cx, 1)
    car_x1 = car_cx - car_outer_w / 2.0
    car_x2 = car_cx + car_outer_w / 2.0

    # 3. Car Guide Rails Snapping (Exact contact with Guide Shoes)
    shoe_offset = 65
    rl_x = car_x1 - shoe_offset
    rr_x = car_x2 + shoe_offset
    car_dbg = int(round(rr_x - rl_x))
    bkt_l = int(round(rl_x))
    bkt_r = int(round(sw_nom - rr_x))

    # 4. Car Y Position (Snapped to Front Door Clearance)
    car_y1 = (plumb_tol / 2.0) + front_clear
    car_y2 = car_y1 + car_outer_d
    car_cy = round((car_y1 + car_y2) / 2.0, 1)
    fgap = int(round(car_y1))
    rgap = int(round(sd_nom - car_y2))

    if not is_cwt_rear:
        cwt_y1 = car_cy - cwt_dbg / 2.0
        cwt_y2 = car_cy + cwt_dbg / 2.0
    cwt_bot = int(round(cwt_y1))
    cwt_top = int(round(sd_nom - cwt_y2))

    # 5. Door Jambs & Architrave Check
    door_x1 = car_cx - dop_w / 2.0
    door_x2 = car_cx + dop_w / 2.0
    jamb_l = int(round(door_x1))
    jamb_r = int(round(sw_nom - door_x2))

    # 6. Rails, Brackets, Ropes & Sheet Metal Cut-List (BOM)
    car_rail_spec = str(raw.get("car_rail", "T90/B (16-75-90)"))
    cwt_rail_spec = str(raw.get("cwt_rail", "T75/B (9-62-75)"))
    rail_total_len = total_h - 100
    rail_bars_5m = math.ceil(rail_total_len / 5000.0)

    bkt_positions = [300]
    curr_h = 300
    while curr_h + 2000 < rail_total_len - 150:
        curr_h += 2000
        bkt_positions.append(curr_h)
    bkt_positions.append(rail_total_len - 150)
    bkt_levels = len(bkt_positions)

    ropes_count = 4 if load_kg <= 630 else 6
    rope_dia = "8 mm" if load_kg <= 630 else "10 mm"
    single_rope_m = round(((total_h * roping_ratio) + 2500) / 1000.0, 1)
    total_rope_m = round(single_rope_m * ropes_count, 1)
    trav_cable_m = round(((travel_mm / 2.0) + 5000) / 1000.0, 1)

    # Sheet Metal Cut-List for Factory
    cut_list = [
        {"part": "Platform Floor Pan (صاج أرضية الكابينة)", "qty": 1, "dim": f"{car_outer_w} x {car_outer_d} x 3.0 mm"},
        {"part": "Ceiling Frame Plate (سقف الكابينة)", "qty": 1, "dim": f"{cw} x {cd} x 2.0 mm"},
        {"part": "Rear Wall Panels (بانوهات الظهر)", "qty": 2 if not is_180 else 0, "dim": f"{int(cw/2)} x {car_h} x 1.5 mm"},
        {"part": "Side Wall Panels (بانوهات الجوانب)", "qty": 4, "dim": f"{int(cd/2)} x {car_h} x 1.5 mm"},
        {"part": "Front Return Columns (أكتاف واجهة الكابينة)", "qty": 2, "dim": f"{int((cw - dop_w)/2)} x {car_h} x 1.5 mm"},
    ]

    # Engineering Validation & Warnings
    warnings = []
    if cw < 700 or cd < 800:
        warnings.append("أبعاد البئر ضيقة جداً ولا تكفي لكابينة قياسية آمنة.")
    if bkt_l < 70 or bkt_r < 70:
        warnings.append(f"مسافة كونسولة السكة ({min(bkt_l, bkt_r)} mm) ضيقة جداً للتثبيت بالجدار.")
    if rgap < 80:
        warnings.append(f"الخلوص الخلفي للكابينة ({rgap} mm) أقل من الحد الآمن للتفاوت الإنشائي.")
    if jamb_l < architrave_w + 15 or jamb_r < architrave_w + 15:
        warnings.append(f"كتف الجدار ({min(jamb_l, jamb_r)} mm) أصغر من عرض برواز الباب ({architrave_w} mm).")
    if not is_hydro and oh_mm < car_h + 1300:
        warnings.append(f"الارتفاع العلوي OH ({oh_mm} mm) أقل من الحد القياسي ({car_h + 1300} mm) — يلزم تطبيق EN 81-21.")
    if not is_hydro and pit_mm < 1050:
        warnings.append(f"عمق الحفرة Pit ({pit_mm} mm) أقل من 1050 mm — يلزم قوائم أمان EN 81-21.")

    return {
        "client": raw.get("client", "VIP CLIENT"),
        "project": raw.get("project", "RIYADH - KSA"),
        "ref_no": raw.get("ref_no", "ET-2026-01"),
        "rev": raw.get("rev", "REV.0"),
        "status_tag": raw.get("status_tag", "FOR APPROVAL"),
        "sw_nom": sw_nom, "sd_nom": sd_nom,
        "sw_net": sw_net, "sd_net": sd_net, "plumb_tol": plumb_tol,
        "is_steel": is_steel, "shaft_mat": shaft_mat,
        "load_kg": load_kg, "persons": persons, "speed": speed,
        "drive_sys": drive_sys, "is_hydro": is_hydro, "roping_ratio": roping_ratio,
        "stops": stops, "travel_mm": travel_mm, "pit_mm": pit_mm,
        "oh_mm": oh_mm, "ffl_mm": ffl_mm, "total_h": total_h,
        "door_type": door_type, "is_telescopic": is_telescopic, "is_semiauto": is_semiauto,
        "open_dir": open_dir, "dop_w": dop_w, "dop_h": dop_h,
        "architrave_w": architrave_w, "rough_w": rough_w, "rough_h": rough_h,
        "is_180": is_180, "is_90": is_90,
        "cwt_pos": cwt_pos, "is_cwt_rear": is_cwt_rear, "is_cwt_right": is_cwt_right,
        "cwt_filler": cwt_filler, "cwt_thick": cwt_thick,
        "cw": cw, "cd": cd, "car_h": car_h,
        "car_outer_w": car_outer_w, "car_outer_d": car_outer_d, "car_area_m2": car_area_m2,
        "car_cx": car_cx, "car_cy": car_cy,
        "car_x1": car_x1, "car_x2": car_x2, "car_y1": car_y1, "car_y2": car_y2,
        "rl_x": rl_x, "rr_x": rr_x, "car_dbg": car_dbg,
        "bkt_l": bkt_l, "bkt_r": bkt_r,
        "cwt_x1": cwt_x1, "cwt_x2": cwt_x2, "cwt_y1": cwt_y1, "cwt_y2": cwt_y2,
        "cwt_dbg": cwt_dbg, "cwt_bot": cwt_bot, "cwt_top": cwt_top,
        "door_x1": door_x1, "door_x2": door_x2, "jamb_l": jamb_l, "jamb_r": jamb_r,
        "fgap": fgap, "rgap": rgap,
        "car_rail_spec": car_rail_spec, "cwt_rail_spec": cwt_rail_spec,
        "rail_total_len": rail_total_len, "rail_bars_5m": rail_bars_5m,
        "bkt_positions": bkt_positions, "bkt_levels": bkt_levels,
        "ropes_count": ropes_count, "rope_dia": rope_dia,
        "single_rope_m": single_rope_m, "total_rope_m": total_rope_m,
        "trav_cable_m": trav_cable_m, "cut_list": cut_list,
        "warnings": warnings,
    }
