import os
from datetime import datetime
from reportlab.lib import colors

C_BLK = colors.HexColor("#0f172a")
C_GRY = colors.HexColor("#475569")
C_RED = colors.HexColor("#dc2626")
C_BLU = colors.HexColor("#1d4ed8")
C_WTR = colors.HexColor("#e2e8f0")

def _dim_v_sec(c, y1, y2, x_dim, x_ext1, x_ext2, label, left=True, col=C_BLK, fs=5.2):
    if abs(y2 - y1) < 1.2:
        return
    c.saveState()
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(0.42)
    sd = -1.0 if left else 1.0
    c.line(x_ext1, y1, x_dim + 3.0 * sd, y1)
    c.line(x_ext2, y2, x_dim + 3.0 * sd, y2)
    c.line(x_dim, y1, x_dim, y2)
    for py in (y1, y2):
        c.line(x_dim - 1.6, py - 1.6, x_dim + 1.6, py + 1.6)
    c.saveState()
    my = (y1 + y2) / 2.0
    c.translate(x_dim + (-2.5 if left else 5.4), my)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    c.setFillColor(colors.white)
    c.rect(-tw / 2.0 - 1.2, -0.5, tw + 2.4, fs + 1.0, fill=1, stroke=0)
    c.setFillColor(col)
    c.drawCentredString(0, 0, label)
    c.restoreState()
    c.restoreState()

def _dim_h_sec(c, x1, x2, y_dim, y_ext1, y_ext2, label, above=True, col=C_BLK, fs=5.2):
    if abs(x2 - x1) < 1.2:
        return
    c.saveState()
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(0.42)
    sd = 1.0 if above else -1.0
    c.line(x1, y_ext1, x1, y_dim + 3.0 * sd)
    c.line(x2, y_ext2, x2, y_dim + 3.0 * sd)
    c.line(x1, y_dim, x2, y_dim)
    for px in (x1, x2):
        c.line(px - 1.6, y_dim - 1.6, px + 1.6, y_dim + 1.6)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    mx = (x1 + x2) / 2.0
    ty = y_dim + 1.8 if above else y_dim - fs - 1.2
    c.setFillColor(colors.white)
    c.rect(mx - tw / 2.0 - 1.2, ty - 0.5, tw + 2.4, fs + 1.0, fill=1, stroke=0)
    c.setFillColor(col)
    c.drawCentredString(mx, ty, label)
    c.restoreState()

def draw_watermark(c, cx, cy):
    """Subtle Diagonal Engineering Watermark"""
    c.saveState()
    c.translate(cx, cy)
    c.rotate(32)
    c.setFillColor(C_WTR)
    c.setFont("Helvetica-Bold", 34)
    c.drawCentredString(0, 12, "ELEVATION TECH ELEVATORS")
    c.setFont("Helvetica-Bold", 14)
    c.drawCentredString(0, -10, "APPROVED SHOP DRAWING - SBC 1101 / EN 81-20")
    c.restoreState()

def draw_vertical_section_page(c, p: dict, lw: float, lh: float):
    """Page 2: Professional Vertical Shaft Section (Pit + Stops + Travel + Overhead + MRL Machine)"""
    c.showPage()
    m, gw = 14, 12
    ix, iy, iw, ih = m + gw, m + gw + 8, lw - 2 * (m + gw), lh - 2 * (m + gw) - 8
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.1)
    c.rect(m, m + 8, lw - 2 * m, lh - 2 * m - 8)
    c.setLineWidth(0.7)
    c.rect(ix, iy, iw, ih)

    # Grid A-G / 1-5
    cols = ["A", "B", "C", "D", "E", "F", "G"]
    cw_g = iw / len(cols)
    c.setFont("Helvetica-Bold", 6.0)
    c.setFillColor(C_BLK)
    for i, ch in enumerate(cols):
        gx = ix + i * cw_g
        if i > 0:
            c.line(gx, m + 8, gx, iy)
            c.line(gx, iy + ih, gx, lh - m)
        c.drawCentredString(gx + cw_g / 2.0, iy - 9.0, ch)
        c.drawCentredString(gx + cw_g / 2.0, iy + ih + 3.5, ch)

    rows = ["5", "4", "3", "2", "1"]
    rh_g = ih / len(rows)
    for j, rch in enumerate(rows):
        gy = iy + j * rh_g
        if j > 0:
            c.line(m, gy, ix, gy)
            c.line(ix + iw, gy, lw - m, gy)
        c.drawCentredString(m + gw / 2.0, gy + rh_g / 2.0 - 2.2, rch)
        c.drawCentredString(ix + iw + gw / 2.0, gy + rh_g / 2.0 - 2.2, rch)

    c.setFont("Helvetica", 4.5)
    c.setFillColor(C_GRY)
    c.drawString(m, m - 1, "VERTICAL SHAFT SECTION (SECTION B-B) | ELEVATION TECH ELEVATORS CO. - RIYADH, KSA")
    c.drawRightString(lw - m, m - 1, f"FILE: {p['ref_no']}_{p['rev']}_SECTION.DWG | SBC 1101 / EN 81-20")

    # Right Title Block (Sheet 02 / 02)
    tb_w = 186
    tx, ty, th = ix + iw - tb_w - 4, iy + 4, ih - 8
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.0)
    c.rect(tx, ty, tb_w, th, fill=1, stroke=1)

    def tb_r(y_t, h_r, l1, v1="", sp=None, l2="", v2=""):
        c.setLineWidth(0.5)
        c.setStrokeColor(C_BLK)
        c.line(tx, y_t - h_r, tx + tb_w, y_t - h_r)
        c.setFillColor(C_GRY)
        c.setFont("Helvetica", 4.9)
        c.drawString(tx + 4, y_t - 6.8, l1)
        if v1 != "":
            c.setFillColor(C_BLK)
            c.setFont("Helvetica-Bold", 6.2)
            c.drawString(tx + 4, y_t - 15.5, str(v1))
        if sp:
            mx = tx + tb_w * sp
            c.line(mx, y_t, mx, y_t - h_r)
            c.setFillColor(C_GRY)
            c.setFont("Helvetica", 4.9)
            c.drawString(mx + 4, y_t - 6.8, l2)
            if v2 != "":
                c.setFillColor(C_BLK)
                c.setFont("Helvetica-Bold", 6.2)
                c.drawString(mx + 4, y_t - 15.5, str(v2))

    y = ty + th
    tb_r(y, 20, "DRAWING TITLE", "VERTICAL SHAFT SECTION (B-B)")
    y -= 20
    tb_r(y, 18, "CUSTOMER", str(p["client"])[:34])
    y -= 18
    tb_r(y, 19, "DATE", datetime.now().strftime("%d/%m/%Y"), 0.36, "PROJECT NAME", str(p["project"])[:24])
    y -= 19
    tb_r(y, 18, "TOTAL SHAFT HEIGHT", f"{int(p['pit_mm'] + p['travel_mm'] + p['oh_mm'])} mm (PIT + TRAVEL + OH)")
    y -= 18
    tb_r(y, 18, "PIT DEPTH (MIN)", f"{p['pit_mm']} mm (WITH BUFFERS & LADDER)")
    y -= 18
    tb_r(y, 18, "TRAVEL / STOPS", f"{p['travel_mm']} mm / {p['stops']} STOPS")
    y -= 18
    tb_r(y, 18, "OVERHEAD (OH)", f"{p['oh_mm']} mm (TOP FLOOR TO SLAB)")
    y -= 18
    tb_r(y, 18, "CLEAR DOOR / ROUGH", f"{p['dop_w']}x{p['dop_h']} / {p['rough_w']}x{p['rough_h']} mm")
    y -= 18
    tb_r(y, 18, "LIFTING HOOK LOAD", "MIN. 2000 KG (CAST IN TOP SLAB)")
    y -= 18

    # Hook & Pit Detail Diagram inside Title Block
    dh_box = y - (ty + 70)
    c.line(tx, ty + 70, tx + tb_w, ty + 70)
    c.setFillColor(C_BLU)
    c.setFont("Helvetica-Bold", 6.0)
    c.drawString(tx + 6, y - 12, "TOP SLAB LIFTING HOOK & PIT DETAILS:")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica", 5.2)
    c.drawString(tx + 6, y - 24, "• HOOK DIAMETER: Ø 25 MM STEEL BAR")
    c.drawString(tx + 6, y - 34, "• PIT LADDER: GALVANIZED STEEL (1.5M ABOVE FFL)")
    c.drawString(tx + 6, y - 44, "• BUFFERS: POLYURETHANE / HYDRAULIC (EN 81-20)")
    c.drawString(tx + 6, y - 54, "• GUIDE RAIL BRACKET PITCH: MAX 2000 MM")
    c.drawString(tx + 6, y - 64, "• TOP RAIL OVERRUN: MIN 150 MM ABOVE CAR SHOE")
    lg = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else None
    if lg and dh_box > 95:
        c.drawImage(lg, tx + tb_w / 2.0 - 26, ty + 74, width=52, height=32, preserveAspectRatio=True, mask="auto")

    y = ty + 70
    tb_r(y, 20, "Sheet No.", "02 / 02", 0.45, "Ref. Drg. No.", f"{p['ref_no']} ({p['rev']})")
    y -= 20
    tb_r(y, 23, "Approved by", p["status_tag"], 0.48, "Designed by", "ENG. BAHAA MANSOUR")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(tx + tb_w / 2.0, ty + 16, "Elevation Tech Elevators Co.")
    c.setFillColor(C_GRY)
    c.setFont("Helvetica", 4.9)
    c.drawCentredString(tx + tb_w / 2.0, ty + 8.5, "Riyadh - Saudi Arabia | EN 81-20 / SBC 1101")
    c.drawCentredString(tx + tb_w / 2.0, ty + 2.5, "Technical Office & Manufacturing Department")

    # Left Viewport: Vertical Shaft Elevation
    vx, vy = ix + 10, iy + 10
    vw, vh = tx - vx - 12, ih - 20
    draw_watermark(c, vx + vw / 2.0, vy + vh / 2.0)

    pit = float(p["pit_mm"])
    trav = float(p["travel_mm"])
    oh = float(p["oh_mm"])
    tot_h = pit + trav + oh
    sd = float(p["sd_nom"])

    # Vertical & Horizontal Scale
    sc_y = (vh - 65.0) / max(1.0, tot_h)
    sc_x = min(0.11, (vw - 170.0) / max(1.0, sd))
    W_sec = sd * sc_x
    ox = vx + (vw - W_sec) / 2.0 - 15.0
    oy_pit = vy + 32.0
    wt = 14.0
    slab_t = 12.0

    y_ffl0 = oy_pit + pit * sc_y
    y_fflt = y_ffl0 + trav * sc_y
    y_slab_bot = y_fflt + oh * sc_y

    # 1. Concrete Shaft Envelope (Pit Slab, Walls, Top Slab)
    c.saveState()
    c.setFillColor(colors.HexColor("#f1f5f9"))
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.1)
    # Left Wall (Front Landing Wall) & Right Wall (Rear Wall)
    c.rect(ox - wt, oy_pit - slab_t, wt, (y_slab_bot - oy_pit) + 2 * slab_t, fill=1, stroke=1)
    c.rect(ox + W_sec, oy_pit - slab_t, wt, (y_slab_bot - oy_pit) + 2 * slab_t, fill=1, stroke=1)
    # Pit Floor Slab & Top Roof Slab
    c.rect(ox - wt, oy_pit - slab_t, W_sec + 2 * wt, slab_t, fill=1, stroke=1)
    c.rect(ox - wt, y_slab_bot, W_sec + 2 * wt, slab_t, fill=1, stroke=1)

    # Lifting Hook in Top Slab
    hk_x = ox + W_sec * 0.5
    c.setLineWidth(1.2)
    c.line(hk_x, y_slab_bot + 4, hk_x, y_slab_bot - 7)
    c.arc(hk_x - 4, y_slab_bot - 13, hk_x + 4, y_slab_bot - 5, 180, 270)
    c.setFont("Helvetica-Bold", 4.8)
    c.setFillColor(C_RED)
    c.drawString(hk_x + 6, y_slab_bot - 10, "HOOK 2000 KG")
    c.restoreState()

    # 2. Landing Floors, Door Openings & FFL Markers
    stops = max(2, int(p["stops"]))
    door_h_px = min(float(p["dop_h"]) * sc_y, (trav * sc_y) / max(1, stops - 1) * 0.72)
    for st in range(stops):
        y_fl = y_ffl0 + (trav * sc_y) * (st / max(1, stops - 1))
        # Floor Slab outside Front Wall
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.setStrokeColor(C_BLK)
        c.setLineWidth(0.7)
        c.rect(ox - wt - 45, y_fl - 8, 45, 8, fill=1, stroke=1)
        # Landing Door Cutout in Front Wall
        c.setFillColor(colors.white)
        c.rect(ox - wt - 0.5, y_fl, wt + 1.0, door_h_px, fill=1, stroke=0)
        c.setStrokeColor(C_BLK)
        c.rect(ox - wt + 2.0, y_fl, wt - 4.0, door_h_px, fill=1, stroke=1)
        # FFL Label
        c.setFillColor(C_BLU)
        c.setFont("Helvetica-Bold", 4.8)
        c.drawRightString(ox - wt - 4, y_fl + 2.5, f"FFL {st + 1}")
        if p["is_180"]:
            c.setFillColor(colors.white)
            c.rect(ox + W_sec - 0.5, y_fl, wt + 1.0, door_h_px, fill=1, stroke=0)
            c.rect(ox + W_sec + 2.0, y_fl, wt - 4.0, door_h_px, fill=1, stroke=1)

    # 3. Guide Rails (Car & CWT) + Brackets
    rx_car = ox + W_sec * 0.45
    rx_cwt = ox + W_sec - 12.0
    c.saveState()
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.4)
    c.line(rx_car, oy_pit, rx_car, y_slab_bot - 6)
    c.setLineWidth(0.9)
    c.line(rx_cwt, oy_pit, rx_cwt, y_slab_bot - 12)
    for by in range(int(oy_pit + 20), int(y_slab_bot - 15), 45):
        c.rect(rx_cwt, by - 1.5, (ox + W_sec) - rx_cwt, 3.0, fill=1, stroke=1)
    c.restoreState()

    # 4. Pit Buffers + Pit Ladder
    c.saveState()
    c.setFillColor(C_RED)
    c.rect(rx_car - 4, oy_pit, 8, 12, fill=1, stroke=1)
    c.rect(rx_cwt - 3.5, oy_pit, 7, 10, fill=1, stroke=1)
    lx_lad = ox + 5.0
    c.setStrokeColor(C_BLU)
    c.setLineWidth(0.8)
    c.line(lx_lad, oy_pit, lx_lad, y_ffl0 + 22)
    c.line(lx_lad + 5, oy_pit, lx_lad + 5, y_ffl0 + 22)
    for ry_l in range(int(oy_pit + 6), int(y_ffl0 + 20), 7):
        c.line(lx_lad, ry_l, lx_lad + 5, ry_l)
    c.restoreState()

    # 5. Car Cabin Flush with Top Landing + MRL Machine Bedplate + Pit Refuge Space
    car_w_px = W_sec * 0.72
    car_x1 = ox + 3.5
    car_y1 = y_fflt
    car_h_px = max(door_h_px + 6.0, float(p["car_h"]) * sc_y)
    c.saveState()
    # Car Cabin Body & Door Leaf
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.0)
    c.rect(car_x1, car_y1, car_w_px, car_h_px, fill=1, stroke=1)
    c.rect(car_x1 + 2.5, car_y1 + 2.5, car_w_px - 5.0, car_h_px - 5.0, fill=0, stroke=1)
    c.setFillColor(colors.HexColor("#f1f5f9"))
    c.rect(car_x1, car_y1, 3.0, door_h_px, fill=1, stroke=1)
    # Roof Balustrade (EN 81-20)
    c.setStrokeColor(C_BLU)
    c.setLineWidth(0.65)
    c.rect(car_x1 + 5, car_y1 + car_h_px, car_w_px - 10, 14, fill=0, stroke=1)

    # Pit Refuge Space Box (EN 81-20 Cl. 5.2.5.8: 500x600x1000mm)
    c.setStrokeColor(colors.HexColor("#15803d"))
    c.setLineWidth(0.75)
    c.setDash(3, 2)
    ref_w = min(22.0, W_sec * 0.28)
    ref_h = min(26.0, (y_ffl0 - oy_pit) * 0.65)
    c.rect(ox + 13.0, oy_pit + 2.0, ref_w, ref_h, fill=0, stroke=1)
    c.setDash()
    c.setFillColor(colors.HexColor("#15803d"))
    c.setFont("Helvetica-Bold", 4.0)
    c.drawString(ox + 14.5, oy_pit + ref_h / 2.0, "REFUGE")

    # Counterweight near Pit
    cwt_h_px = 44.0
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setStrokeColor(C_BLK)
    c.rect(rx_cwt - 4.0, oy_pit + 16, 8.0, cwt_h_px, fill=1, stroke=1)

    # MRL Machine Bedplate Beam spanning Shaft Walls + Gearless Machine
    y_beam = y_slab_bot - 18.0
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.rect(ox - 4, y_beam, W_sec + 8, 4.5, fill=1, stroke=1)
    c.setFillColor(C_BLU)
    c.rect(rx_car - 10, y_beam + 4.5, 24, 11, fill=1, stroke=1)
    c.circle(rx_car + 2, y_beam + 10, 4.5, fill=1, stroke=1)

    # Suspension Ropes (Solid for Car, Dashed Behind Car for CWT)
    c.setStrokeColor(C_RED)
    c.setLineWidth(0.55)
    c.line(rx_car - 2, y_beam + 10, rx_car - 2, car_y1 + car_h_px)
    c.line(rx_car + 6, y_beam + 10, rx_cwt, y_beam + 4.5)
    c.setDash(3, 2)
    c.line(rx_cwt, y_beam + 4.5, rx_cwt, oy_pit + 16 + cwt_h_px)
    c.restoreState()

    # 6. Vertical Dimension Chains (Left: Pit / Individual Floor-to-Floor / OH / Total)
    x_dl1 = ox - wt - 55
    x_dl2 = ox - wt - 70
    _dim_v_sec(c, oy_pit, y_ffl0, x_dl1, ox - wt, ox - wt - 45, f"PIT {p['pit_mm']}", True, C_RED)
    fl_step_mm = int(round(trav / max(1, stops - 1)))
    for st in range(stops - 1):
        yf_a = y_ffl0 + (trav * sc_y) * (st / max(1, stops - 1))
        yf_b = y_ffl0 + (trav * sc_y) * ((st + 1) / max(1, stops - 1))
        _dim_v_sec(c, yf_a, yf_b, x_dl1, ox - wt - 45, ox - wt - 45, f"H{st+1}={fl_step_mm}", True, C_BLK)
    _dim_v_sec(c, y_fflt, y_slab_bot, x_dl1, ox - wt - 45, ox - wt, f"OH {p['oh_mm']}", True, C_BLU)
    _dim_v_sec(c, oy_pit, y_slab_bot, x_dl2, ox - wt, ox - wt, f"TOTAL {int(tot_h)} MM", True, C_BLK)

    x_dr1 = ox + W_sec + wt + 12
    _dim_v_sec(c, y_ffl0, y_ffl0 + door_h_px, x_dr1, ox - wt, ox - wt, f"DOOR H {p['dop_h']}", False, C_BLK)
    _dim_v_sec(c, car_y1, car_y1 + car_h_px, x_dr1, car_x1 + car_w_px, car_x1 + car_w_px, f"CAR H {p['car_h']}", False, C_RED)
    _dim_v_sec(c, car_y1 + car_h_px, y_slab_bot, x_dr1, car_x1 + car_w_px, ox + W_sec, f"REFUGE CLEAR", False, C_BLU)
    _dim_h_sec(c, ox, ox + W_sec, oy_pit - slab_t - 12, oy_pit - slab_t, oy_pit - slab_t, f"SHAFT DEPTH {p['sd_nom']}", False, C_BLK)

    # 7. Structural Reaction Loads Box for Civil Consultant (EN 81-20)
    c.saveState()
    rx_b, ry_b, rw_b, rh_b = ix + 6, iy + 6, 175, 44
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.6)
    c.rect(rx_b, ry_b, rw_b, rh_b, fill=1, stroke=1)
    c.setFillColor(C_RED)
    c.setFont("Helvetica-Bold", 5.0)
    c.drawString(rx_b + 4, ry_b + rh_b - 7.5, "STRUCTURAL PIT REACTION LOADS (EN 81-20):")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica", 4.6)
    load_kg = float(p.get("load_kg", 630))
    r1_kn = round((load_kg * 2.2 * 9.81) / 1000.0, 1)
    r2_kn = round((load_kg * 1.5 * 9.81) / 1000.0, 1)
    p1_kn = round((load_kg * 3.8 * 9.81) / 1000.0, 1)
    c.drawString(rx_b + 4, ry_b + rh_b - 14.5, f"• CAR GUIDE RAIL LOAD (R1): {r1_kn} kN (EACH RAIL)")
    c.drawString(rx_b + 4, ry_b + rh_b - 20.5, f"• CWT GUIDE RAIL LOAD (R2): {r2_kn} kN (EACH RAIL)")
    c.drawString(rx_b + 4, ry_b + rh_b - 26.5, f"• CAR BUFFER IMPACT (P1): {p1_kn} kN | CWT BUFFER: {round(p1_kn*0.65, 1)} kN")
    c.drawString(rx_b + 4, ry_b + rh_b - 32.5, "• OVERHEAD HOOK TEST LOAD: 20.0 kN (2000 KG STATIC)")
    c.restoreState()
    
