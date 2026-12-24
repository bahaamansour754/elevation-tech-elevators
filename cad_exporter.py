import io
import ezdxf
from ezdxf import units
from datetime import datetime


def build_dxf_bytes(p: dict) -> bytes:
    """
    مولد ملفات AutoCAD R2010 (.DXF) بمقياس 1:1 بالملليمتر وطبقات هندسية ملونة.
    """
    doc = ezdxf.new("R2010", setup=True)
    doc.units = units.MM
    msp = doc.modelspace()

    # Define CAD Layers
    layers = [
        ("01_WALLS", 7, "CONTINUOUS"),
        ("02_CAR_SLING", 5, "CONTINUOUS"),
        ("03_GUIDE_RAILS", 3, "CONTINUOUS"),
        ("04_COUNTERWEIGHT", 2, "CONTINUOUS"),
        ("05_DOORS", 1, "CONTINUOUS"),
        ("06_CENTERLINES", 1, "CENTER"),
        ("07_DIMENSIONS", 4, "CONTINUOUS"),
        ("08_TITLE_BLOCK", 7, "CONTINUOUS"),
    ]
    for name, color, ltype in layers:
        if name not in doc.layers:
            doc.layers.add(name, color=color, linetype=ltype)

    # Custom Dimension Style scaled for 1:20 Shop Drawing
    if "ELEV_1_20" not in doc.dimstyles:
        ds = doc.dimstyles.new("ELEV_1_20")
        ds.dxf.dimtxt = 42.0
        ds.dxf.dimasz = 32.0
        ds.dxf.dimexe = 22.0
        ds.dxf.dimexo = 15.0
        ds.dxf.dimgap = 12.0
        ds.dxf.dimdec = 0
        ds.dxf.dimclrd = 4
        ds.dxf.dimclre = 4
        ds.dxf.dimclrt = 7

    W = float(p["sw_nom"])
    D = float(p["sd_nom"])
    wt = 150.0 if p["is_steel"] else 200.0

    # 1. Shaft Walls (0,0 = Bottom-Left Inner Corner)
    msp.add_lwpolyline([(0, 0), (W, 0), (W, D), (0, D)], close=True, dxfattribs={"layer": "01_WALLS", "lineweight": 35})
    msp.add_lwpolyline([(-wt, -wt), (W + wt, -wt), (W + wt, D + wt), (-wt, D + wt)], close=True, dxfattribs={"layer": "01_WALLS", "lineweight": 50})

    hatch = msp.add_hatch(color=8, dxfattribs={"layer": "01_WALLS"})
    hatch.set_pattern_fill("ANSI31" if p["is_steel"] else "AR-CONC", scale=8.0 if p["is_steel"] else 2.5)
    hatch.paths.add_polyline_path([(-wt, -wt), (W + wt, -wt), (W + wt, D + wt), (-wt, D + wt)], is_closed=True)
    hatch.paths.add_polyline_path([(0, 0), (W, 0), (W, D), (0, D)], is_closed=True)

    # 2. Car Cabin & Sling
    cx1, cy1 = float(p["car_x1"]), float(p["car_y1"])
    cx2, cy2 = float(p["car_x2"]), float(p["car_y2"])
    clx, cly = float(p["car_cx"]), float(p["car_cy"])
    wtk = 35.0

    msp.add_lwpolyline([(cx1, cy1), (cx2, cy1), (cx2, cy2), (cx1, cy2)], close=True, dxfattribs={"layer": "02_CAR_SLING", "lineweight": 35})
    msp.add_lwpolyline([(cx1 + wtk, cy1 + wtk), (cx2 - wtk, cy1 + wtk), (cx2 - wtk, cy2 - wtk), (cx1 + wtk, cy2 - wtk)], close=True, dxfattribs={"layer": "02_CAR_SLING", "lineweight": 25})
    # Car Sling Channel
    msp.add_lwpolyline([(cx1 - 45, cly - 75), (cx2 + 45, cly - 75), (cx2 + 45, cly + 75), (cx1 - 45, cly + 75)], close=True, dxfattribs={"layer": "02_CAR_SLING"})

    # Centerlines
    msp.add_line((clx, -wt - 120), (clx, D + wt + 120), dxfattribs={"layer": "06_CENTERLINES"})
    msp.add_line((-wt - 120, cly), (W + wt + 120, cly), dxfattribs={"layer": "06_CENTERLINES"})

    # 3. Car Guide Rails (T-Profile) & Wall Brackets
    def draw_t_rail_dxf(x, y, angle_deg=0):
        # T90/B base 90mm, height 75mm, blade 16mm
        pts = [(-45, 0), (45, 0), (45, 10), (8, 12), (8, 75), (-8, 75), (-8, 12), (-45, 10)]
        pl = msp.add_lwpolyline(pts, close=True, dxfattribs={"layer": "03_GUIDE_RAILS", "lineweight": 30})
        if angle_deg != 0:
            pl.rotate_z(angle_deg)
        pl.translate(x, y, 0)

    rl_x, rr_x = float(p["rl_x"]), float(p["rr_x"])
    draw_t_rail_dxf(rl_x - 75, cly, -90)
    draw_t_rail_dxf(rr_x + 75, cly, 90)
    # Brackets snapped to walls
    msp.add_lwpolyline([(0, cly - 40), (rl_x - 75, cly - 40), (rl_x - 75, cly + 40), (0, cly + 40)], close=True, dxfattribs={"layer": "03_GUIDE_RAILS"})
    msp.add_lwpolyline([(rr_x + 75, cly - 40), (W, cly - 40), (W, cly + 40), (rr_x + 75, cly + 40)], close=True, dxfattribs={"layer": "03_GUIDE_RAILS"})

    # 4. Counterweight & Rails
    cwx1, cwx2 = float(p["cwt_x1"]), float(p["cwt_x2"])
    cwy1, cwy2 = float(p["cwt_y1"]), float(p["cwt_y2"])
    msp.add_lwpolyline([(cwx1, cwy1), (cwx2, cwy1), (cwx2, cwy2), (cwx1, cwy2)], close=True, dxfattribs={"layer": "04_COUNTERWEIGHT", "lineweight": 35})

    if p["is_cwt_rear"]:
        cwcy = (cwy1 + cwy2) / 2.0
        draw_t_rail_dxf(cwx1 - 62, cwcy, -90)
        draw_t_rail_dxf(cwx2 + 62, cwcy, 90)
        msp.add_line((cwx1 - 62, cwcy), (cwx1 - 62, D), dxfattribs={"layer": "03_GUIDE_RAILS"})
        msp.add_line((cwx2 + 62, cwcy), (cwx2 + 62, D), dxfattribs={"layer": "03_GUIDE_RAILS"})
    else:
        cwcx = (cwx1 + cwx2) / 2.0
        draw_t_rail_dxf(cwcx, cwy1 - 62, 0)
        draw_t_rail_dxf(cwcx, cwy2 + 62, 180)
        wx = W if p["is_cwt_right"] else 0.0
        msp.add_line((wx, cwy1 - 62), (cwcx, cwy1 - 62), dxfattribs={"layer": "03_GUIDE_RAILS"})
        msp.add_line((wx, cwy2 + 62), (cwcx, cwy2 + 62), dxfattribs={"layer": "03_GUIDE_RAILS"})
        # Ropes to Car Center
        msp.add_line((cwcx, cly), (clx, cly), dxfattribs={"layer": "06_CENTERLINES"})

    # 5. Doors (Landing Sill + Car Door Operator)
    def draw_door_dxf(y_wall, is_top=False):
        dx1, dx2 = float(p["door_x1"]), float(p["door_x2"])
        dop = float(p["dop_w"])
        yw = y_wall if is_top else (y_wall - wt)
        # Clear opening cut
        msp.add_lwpolyline([(dx1, yw), (dx2, yw), (dx2, yw + wt), (dx1, yw + wt)], close=True, dxfattribs={"layer": "05_DOORS"})
        # Landing Sill
        ys = (y_wall + 10) if is_top else (y_wall - 100)
        msp.add_lwpolyline([(dx1, ys), (dx2, ys), (dx2, ys + 90), (dx1, ys + 90)], close=True, dxfattribs={"layer": "05_DOORS", "lineweight": 30})
        # Car Door & Operator
        yc = (cy2 + 15) if is_top else (cy1 - 125)
        pl = (dop * 0.15) if p["is_telescopic"] else (dop * 0.45)
        pr = (dop * 0.85) if p["is_telescopic"] else (dop * 0.45)
        msp.add_lwpolyline([(dx1 - pl, yc), (dx2 + pr, yc), (dx2 + pr, yc + 110), (dx1 - pl, yc + 110)], close=True, dxfattribs={"layer": "02_CAR_SLING"})

    draw_door_dxf(0.0, False)
    if p["is_180"]:
        draw_door_dxf(D, True)

    # 6. Linear Dimensions (Snapped Tiers)
    dim_kw = {"dimstyle": "ELEV_1_20", "dxfattribs": {"layer": "07_DIMENSIONS"}}
    # Top Horizontal Chain (Brackets & Car DBG)
    msp.add_linear_dim(base=(0, D + wt + 160), p1=(0, D), p2=(rl_x, D), **dim_kw).render()
    msp.add_linear_dim(base=(0, D + wt + 160), p1=(rl_x, D), p2=(rr_x, D), **dim_kw).render()
    msp.add_linear_dim(base=(0, D + wt + 160), p1=(rr_x, D), p2=(W, D), **dim_kw).render()
    msp.add_linear_dim(base=(0, D + wt + 320), p1=(0, D), p2=(W, D), **dim_kw).render()

    # Bottom Horizontal Chain (Jambs & Door Opening)
    msp.add_linear_dim(base=(0, -wt - 160), p1=(0, 0), p2=(p["door_x1"], 0), **dim_kw).render()
    msp.add_linear_dim(base=(0, -wt - 160), p1=(p["door_x1"], 0), p2=(p["door_x2"], 0), **dim_kw).render()
    msp.add_linear_dim(base=(0, -wt - 160), p1=(p["door_x2"], 0), p2=(W, 0), **dim_kw).render()

    # Right Vertical Chain (Shaft Depth & Clearances)
    msp.add_linear_dim(base=(W + wt + 160, 0), p1=(W, 0), p2=(W, cy1), angle=90, **dim_kw).render()
    msp.add_linear_dim(base=(W + wt + 160, 0), p1=(W, cy1), p2=(W, cy2), angle=90, **dim_kw).render()
    msp.add_linear_dim(base=(W + wt + 160, 0), p1=(W, cy2), p2=(W, D), angle=90, **dim_kw).render()
    msp.add_linear_dim(base=(W + wt + 320, 0), p1=(W, 0), p2=(W, D), angle=90, **dim_kw).render()

    # Cabin Inner Dimensions
    msp.add_linear_dim(base=(0, cy1 + p["car_outer_d"] * 0.72), p1=(cx1 + wtk, cy1 + wtk), p2=(cx2 - wtk, cy1 + wtk), **dim_kw).render()
    msp.add_linear_dim(base=(cx1 + p["car_outer_w"] * 0.75, 0), p1=(cx2 - wtk, cy1 + wtk), p2=(cx2 - wtk, cy2 - wtk), angle=90, **dim_kw).render()

    # 7. Engineering Title Block (Right Side)
    tb_x = W + wt + 550
    tb_y = -wt
    tb_w = 1350
    tb_h = D + 2 * wt
    msp.add_lwpolyline([(tb_x, tb_y), (tb_x + tb_w, tb_y), (tb_x + tb_w, tb_y + tb_h), (tb_x, tb_y + tb_h)], close=True, dxfattribs={"layer": "08_TITLE_BLOCK", "lineweight": 40})

    info_lines = [
        f"ELEVATION TECH ELEVATORS CO. (RIYADH)",
        f"REF: {p['ref_no']} | {p['rev']} | {p['status_tag']}",
        f"DATE: {datetime.now().strftime('%d/%m/%Y')}",
        f"CLIENT: {p['client']}",
        f"PROJECT: {p['project']}",
        f"SHAFT NOMINAL: {p['sw_nom']} x {p['sd_nom']} mm ({p['shaft_mat']})",
        f"CAR INNER: {p['cw']} x {p['cd']} x {p['car_h']} mm",
        f"LOAD / SPEED: {p['load_kg']} KG ({p['persons']}P) @ {p['speed']}",
        f"DRIVE SYSTEM: {p['drive_sys']}",
        f"DOOR: {p['door_type']} ({p['dop_w']} x {p['dop_h']} mm)",
        f"CAR RAIL: {p['car_rail_spec']} (DBG {p['car_dbg']} mm)",
        f"CWT RAIL: {p['cwt_rail_spec']} ({p['cwt_pos']})",
        f"STOPS / TRAVEL: {p['stops']} STOPS / {p['travel_mm']} mm",
        f"PIT / OH: {p['pit_mm']} mm / {p['oh_mm']} mm",
        f"DESIGNED BY: ENG. BAHAA MANSOUR",
    ]
    curr_y = tb_y + tb_h - 110
    step_y = max(110.0, (tb_h - 160) / len(info_lines))
    for idx, line in enumerate(info_lines):
        h_txt = 52 if idx == 0 else 40
        msp.add_text(line, dxfattribs={"layer": "08_TITLE_BLOCK", "height": h_txt, "insert": (tb_x + 50, curr_y)})
        msp.add_line((tb_x, curr_y - 30), (tb_x + tb_w, curr_y - 30), dxfattribs={"layer": "08_TITLE_BLOCK"})
        curr_y -= step_y

    stream = io.StringIO()
    doc.write(stream)
    return stream.getvalue().encode("utf-8")
