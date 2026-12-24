import io
import os
from datetime import datetime
import ezdxf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from section_drawer import draw_watermark, draw_vertical_section_page
from arabic_helper import draw_bilingual

C_BLK = colors.HexColor("#0f172a")
C_GRY = colors.HexColor("#475569")
C_LGT = colors.HexColor("#94a3b8")
C_RED = colors.HexColor("#dc2626")
C_BLU = colors.HexColor("#1d4ed8")

def _draw_rail_assembly(c, rx: float, ry: float, wall_x: float, is_left: bool = True):
    """Mechanical T-Rail + Rail Clips + Wall L-Bracket + Concrete Anchor Bolts (No Cabin Clash)"""
    c.saveState()
    d = 1.0 if is_left else -1.0
    # 1. Wall Baseplate & Expansion Anchor Bolts on Concrete Face
    c.setFillColor(C_BLU)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.6)
    c.rect(wall_x - (1.5 if is_left else 0.0), ry - 6.5, 1.5, 13.0, fill=1, stroke=1)
    for by in (ry - 4.5, ry + 4.5):
        c.line(wall_x, by, wall_x - 3.5 * d, by)

    # 2. L-Bracket Arm from Wall Face to Back of Rail Base
    base_back_x = rx - 3.5 * d
    arm_len = abs(base_back_x - wall_x)
    if arm_len > 1.0:
        c.setFillColor(colors.HexColor("#dbeafe"))
        c.setStrokeColor(C_BLU)
        c.setLineWidth(0.55)
        c.rect(min(wall_x, base_back_x), ry - 2.2, arm_len, 4.4, fill=1, stroke=1)

    # 3. Rail Clips holding Rail Base
    c.setFillColor(C_RED)
    c.rect(base_back_x - (0.8 if is_left else 0.0), ry - 5.2, 0.8, 2.0, fill=1, stroke=0)
    c.rect(base_back_x - (0.8 if is_left else 0.0), ry + 3.2, 0.8, 2.0, fill=1, stroke=0)

    # 4. Crisp T-Profile Guide Rail (Base + Blade pointing toward Cabin)
    c.setFillColor(C_BLK)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.6)
    c.rect(base_back_x - (0.0 if is_left else 1.6), ry - 4.8, 1.6, 9.6, fill=1, stroke=1)
    tip_x = rx + 2.8 * d
    c.rect(min(base_back_x, tip_x), ry - 0.9, abs(tip_x - base_back_x), 1.8, fill=1, stroke=1)
    c.restoreState()
def _draw_t_icon(c, cx, cy, s=1.0):
    c.saveState()
    c.translate(cx, cy)
    c.scale(s, s)
    c.setFillColor(C_BLK)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.45)
    p = c.beginPath()
    p.moveTo(-7.5, 0)
    p.lineTo(7.5, 0)
    p.lineTo(7.5, 2.0)
    p.lineTo(2.0, 2.6)
    p.lineTo(1.5, 13.0)
    p.lineTo(-1.5, 13.0)
    p.lineTo(-2.0, 2.6)
    p.lineTo(-7.5, 2.0)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    c.restoreState()

def _dim_h(c, x1, x2, y_dim, y_ext1, y_ext2, label, above=True, col=C_BLK, fs=5.1):
    if abs(x2 - x1) < 1.2:
        return
    c.saveState()
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(0.4)
    sd = 1.0 if above else -1.0
    c.line(x1, y_ext1, x1, y_dim + 3.0 * sd)
    c.line(x2, y_ext2, x2, y_dim + 3.0 * sd)
    c.line(x1, y_dim, x2, y_dim)
    for px in (x1, x2):
        c.line(px - 1.5, y_dim - 1.5, px + 1.5, y_dim + 1.5)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    mx = (x1 + x2) / 2.0
    ty = y_dim + 1.8 if above else y_dim - fs - 1.2
    c.setFillColor(colors.white)
    c.rect(mx - tw / 2.0 - 1.2, ty - 0.5, tw + 2.4, fs + 1.0, fill=1, stroke=0)
    c.setFillColor(col)
    c.drawCentredString(mx, ty, label)
    c.restoreState()

def _dim_v(c, y1, y2, x_dim, x_ext1, x_ext2, label, left=True, col=C_BLK, fs=5.1):
    if abs(y2 - y1) < 1.2:
        return
    c.saveState()
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(0.4)
    sd = -1.0 if left else 1.0
    c.line(x_ext1, y1, x_dim + 3.0 * sd, y1)
    c.line(x_ext2, y2, x_dim + 3.0 * sd, y2)
    c.line(x_dim, y1, x_dim, y2)
    for py in (y1, y2):
        c.line(x_dim - 1.5, py - 1.5, x_dim + 1.5, py + 1.5)
    c.saveState()
    my = (y1 + y2) / 2.0
    c.translate(x_dim + (-2.4 if left else 5.3), my)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    c.setFillColor(colors.white)
    c.rect(-tw / 2.0 - 1.2, -0.5, tw + 2.4, fs + 1.0, fill=1, stroke=0)
    c.setFillColor(col)
    c.drawCentredString(0, 0, label)
    c.restoreState()
    c.restoreState()

def render_cad_sheet_pdf(p: dict) -> bytes:
    buf = io.BytesIO()
    lw, lh = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(lw, lh))

    # 1. Outer Grid Frame (A-G / 1-5)
    m, gw = 14, 12
    ix, iy, iw, ih = m + gw, m + gw + 8, lw - 2 * (m + gw), lh - 2 * (m + gw) - 8
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.1)
    c.rect(m, m + 8, lw - 2 * m, lh - 2 * m - 8)
    c.setLineWidth(0.7)
    c.rect(ix, iy, iw, ih)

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
    c.drawString(m, m - 1, "THIS DRAWING AND DESIGN IS THE PROPERTY OF ELEVATION TECH ELEVATORS CO. MUST NOT BE COPIED WITHOUT WRITTEN PERMISSION.")
    c.drawRightString(lw - m, m - 1, f"FILE: {p['ref_no']}{p['rev']}{p['sw_nom']}x{p['sd_nom']}.DWG | SCALE 1:20 (MM)")

    # 2. Right Title Block
    tb_w = 186
    tx, ty, th = ix + iw - tb_w - 4, iy + 4, ih - 8
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.0)
    c.rect(tx, ty, tb_w, th, fill=1, stroke=1)

    def tb_row(y_top, h_r, l1, v1="", sp=None, l2="", v2=""):
        c.setLineWidth(0.5)
        c.setStrokeColor(C_BLK)
        c.line(tx, y_top - h_r, tx + tb_w, y_top - h_r)
        c.setFillColor(C_GRY)
        c.setFont("Helvetica", 4.9)
        c.drawString(tx + 4, y_top - 6.8, l1)
        if v1 != "":
            c.setFillColor(C_BLK)
            c.setFont("Helvetica-Bold", 6.2)
            c.drawString(tx + 4, y_top - 15.5, str(v1))
        if sp:
            mx = tx + tb_w * sp
            c.line(mx, y_top, mx, y_top - h_r)
            c.setFillColor(C_GRY)
            c.setFont("Helvetica", 4.9)
            c.drawString(mx + 4, y_top - 6.8, l2)
            if v2 != "":
                c.setFillColor(C_BLK)
                c.setFont("Helvetica-Bold", 6.2)
                c.drawString(mx + 4, y_top - 15.5, str(v2))

    y = ty + th
    scheme = f"{'STEEL' if p['is_steel'] else 'CONC'} {p['sw_nom']}.{p['sd_nom']}.{p['cw']}.{p['cd']}"
    tb_row(y, 20, "LIFT SCHEME NAME", scheme)
    y -= 20
    tb_row(y, 18, "CUSTOMER", str(p["client"])[:34])
    y -= 18
    tb_row(y, 19, "DATE", datetime.now().strftime("%d/%m/%Y"), 0.36, "PROJECT NAME", str(p["project"])[:24])
    y -= 19
    tb_row(y, 18, "SHAFT", f"{p['sw_nom']} x {p['sd_nom']} mm (NET {p['sw_net']} x {p['sd_net']})")
    y -= 18
    tb_row(y, 18, "ROPING", p["drive_sys"])
    y -= 18
    tb_row(y, 18, "CAR FRAME", f"CENTER SLING (CAR DBG {p['car_dbg']} mm)")
    y -= 18
    tb_row(y, 18, "DOOR TYPE", f"{p['door_type']} ({p['open_dir']})")
    y -= 18
    tb_row(y, 18, "DOOR SIZE", f"{p['dop_w']} x {p['dop_h']} mm (ROUGH {p['rough_w']} x {p['rough_h']})")
    y -= 18
    tb_row(y, 18, "CAR HEIGHT", f"{p['car_h']} mm (INNER {p['cw']} x {p['cd']})")
    y -= 18

    rh = 40
    c.line(tx, y - rh, tx + tb_w, y - rh)
    mx1, mx2 = tx + tb_w * 0.37, tx + tb_w * 0.74
    c.line(mx1, y, mx1, y - rh)
    c.line(mx2, y, mx2, y - rh)
    c.setFillColor(C_GRY)
    c.setFont("Helvetica-Bold", 4.9)
    c.drawString(tx + 4, y - 7.5, "CAR RAIL")
    c.drawString(mx1 + 4, y - 7.5, "CW RAIL")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica-Bold", 5.8)
    c.drawString(tx + 4, y - 35.5, p["car_rail_spec"])
    c.drawString(mx1 + 4, y - 35.5, p["cwt_rail_spec"])
    _draw_t_icon(c, tx + (mx1 - tx) / 2.0, y - 24, 1.0)
    _draw_t_icon(c, mx1 + (mx2 - mx1) / 2.0, y - 24, 0.88)
    _draw_t_icon(c, mx2 + (tx + tb_w - mx2) / 2.0, y - 23, 1.2)
    c.setFont("Helvetica", 4.5)
    c.drawCentredString(mx2 + (tx + tb_w - mx2) / 2.0, y - 35.5, "B - H - K")
    y -= rh

    tb_row(y, 18, "PULLY Ø", "Ø 400 mm", 0.48, "CAPACITY", f"{p['load_kg']} KG ({p['speed']})")
    y -= 18
    tb_row(y, 18, "OVER HEAD", f"{p['oh_mm']} mm", 0.48, "PIT", f"{p['pit_mm']} mm")
    y -= 18
    tb_row(y, 18, "MACHINE TYPE", f"GEARLESS • {p['stops']} STOPS / {p['travel_mm']} mm")
    y -= 18

    logo_h = y - (ty + 70)
    c.line(tx, ty + 70, tx + tb_w, ty + 70)
    lg = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else None
    if lg and logo_h > 26:
        c.drawImage(lg, tx + tb_w / 2.0 - 28, ty + 70 + (logo_h - 36) / 2.0, width=56, height=36, preserveAspectRatio=True, mask="auto")
    else:
        c.setFillColor(C_BLU)
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(tx + tb_w / 2.0, ty + 70 + logo_h / 2.0 - 4, "ELEVATION TECH")

    y = ty + 70
    tb_row(y, 20, "Sheet No.", "01 / 01", 0.45, "Ref. Drg. No.", f"{p['ref_no']} ({p['rev']})")
    y -= 20
    tb_row(y, 23, "Approved by", p["status_tag"], 0.48, "Designed by", "ENG. BAHAA MANSOUR")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(tx + tb_w / 2.0, ty + 16, "Elevation Tech Elevators Co.")
    c.setFillColor(C_GRY)
    c.setFont("Helvetica", 4.9)
    c.drawCentredString(tx + tb_w / 2.0, ty + 8.5, "Riyadh - Saudi Arabia | EN 81-20 / SBC 1101")
    c.drawCentredString(tx + tb_w / 2.0, ty + 2.5, "Technical Office & Manufacturing Department")
    # 3. Left CAD Viewport (All Mechanical Assemblies & Full Dimensions)
    cad_x, cad_y = ix + 6, iy + 6
    cad_w, cad_h = tx - cad_x - 8, ih - 12
    sw, sd = float(p["sw_nom"]), float(p["sd_nom"])
    sc = min((cad_w - 140.0) / max(1.0, sw), (cad_h - 120.0) / max(1.0, sd))
    W, D = sw * sc, sd * sc
    ox = cad_x + (cad_w - W) / 2.0 + 14.0
    oy = cad_y + (cad_h - D) / 2.0 + 20.0
    
    wt = 11.0 if p["is_steel"] else 15.0

    # Shaft Walls + Concrete Hatch
    c.saveState()
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.1)
    c.rect(ox - wt, oy - wt, W + 2 * wt, D + 2 * wt, fill=1, stroke=1)
    if p["is_steel"]:
        c.setFillColor(C_BLK)
        for sx in (ox - wt, ox + W):
            for sy in (oy - wt, oy + D):
                c.rect(sx, sy, wt, wt, fill=1, stroke=1)
    else:
        c.setStrokeColor(C_BLU)
        c.setFillColor(C_BLU)
        c.setLineWidth(0.4)
        for gx in range(int(ox - wt + 12), int(ox + W + wt - 12), 34):
            for gy in (oy - wt + 4.5, oy + D + 4.5):
                c.line(gx, gy, gx + 4.5, gy + 5.0)
                c.line(gx + 4.5, gy + 5.0, gx + 6.5, gy + 1.5)
                c.line(gx + 6.5, gy + 1.5, gx, gy)
                c.circle(gx + 16, gy + 4.0, 0.5, fill=1, stroke=0)
        for gy in range(int(oy + 12), int(oy + D - 12), 34):
            for gx in (ox - wt + 4.5, ox + W + 4.5):
                c.line(gx, gy, gx + 4.5, gy + 5.0)
                c.line(gx + 4.5, gy + 5.0, gx + 6.5, gy + 1.5)
                c.line(gx + 6.5, gy + 1.5, gx, gy)
                c.circle(gx + 5.0, gy + 16, 0.5, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.1)
    c.rect(ox, oy, W, D, fill=1, stroke=1)
    c.restoreState()

    # Car & Rail Coordinates (Smart 90° Rucksack Layout)
    cx1 = ox + p["car_x1"] * sc
    cwp = p["car_outer_w"] * sc
    cdp = p["car_outer_d"] * sc
    # Snap Car Front Wall flush against Car Door (Eliminate artificial neck gap)
    door_stack_h = 6.5 + 2.4 + 7.5  # Landing Door + 35mm Clearance + Car Door
    cy1 = oy + door_stack_h
    if p["is_180"]:
        cdp = (oy + D - door_stack_h) - cy1
    is_90 = bool(p.get("is_90"))
    side_door_right = is_90 and (not p.get("is_cwt_right"))
    if is_90:
        if side_door_right:
            cwp = (ox + W - door_stack_h) - cx1
        else:
            cx1 = ox + door_stack_h
    clx = cx1 + cwp / 2.0
    cly = cy1 + cdp / 2.0
    rlx = ox + p["rl_x"] * sc
    rrx = ox + p["rr_x"] * sc
    dx = ox + p["door_x1"] * sc
    dopp = p["dop_w"] * sc
    c.saveState()
    if not is_90:
        # Standard Center-Guided Car Sling & Guide Shoes
        c.setFillColor(colors.white)
        c.setStrokeColor(C_BLK)
        c.setLineWidth(0.75)
        c.rect(rlx - 5.0, cly - 7.0, (rrx - rlx) + 10.0, 14.0, fill=1, stroke=1)
        c.line(rlx - 5.0, cly - 4.0, rrx + 5.0, cly - 4.0)
        c.line(rlx - 5.0, cly + 4.0, rrx + 5.0, cly + 4.0)
        for bx in range(int(rlx + 12), int(rrx - 10), 16):
            c.circle(bx, cly - 5.5, 0.7, fill=0, stroke=1)
            c.circle(bx, cly + 5.5, 0.7, fill=0, stroke=1)
        c.setFillColor(colors.white)
        c.rect(rlx - 5.5, cly - 9.5, 11.0, 19.0, fill=1, stroke=1)
        c.rect(rrx - 5.5, cly - 9.5, 11.0, 19.0, fill=1, stroke=1)
    else:
        # 90° Rucksack Cantilever Sling (Two Rails on Safe Side, Clear of Door & CWT)
        rx_safe = rlx if side_door_right else rrx
        ry_1 = cy1 + cdp * 0.25
        ry_2 = cy1 + cdp * 0.75
        c.setFillColor(colors.white)
        c.setStrokeColor(C_BLK)
        c.setLineWidth(0.75)
        # Cantilever Arms
        arm_x1 = min(rx_safe, cx1 + cwp * 0.5)
        arm_x2 = max(rx_safe, cx1 + cwp * 0.5)
        for ry_i in (ry_1, ry_2):
            c.rect(arm_x1, ry_i - 5.0, arm_x2 - arm_x1, 10.0, fill=1, stroke=1)
            c.rect(rx_safe - 5.5, ry_i - 8.5, 11.0, 17.0, fill=1, stroke=1)

    # Car Walls + Rear Handrail
    c.setFillColor(colors.white)
    c.setLineWidth(1.15)
    c.rect(cx1, cy1, cwp, cdp, fill=1, stroke=1)
    c.setLineWidth(0.55)
    c.rect(cx1 + 3.2, cy1 + 3.2, cwp - 6.4, cdp - 6.4, fill=0, stroke=1)
    if not p["is_180"] and not is_90:
        c.line(cx1 + 10, cy1 + cdp - 6.0, cx1 + cwp - 10, cy1 + cdp - 6.0)

    # Diverting Pulleys (Auto-oriented for Center vs 90° Rucksack) & Centerlines
    c.setStrokeColor(C_BLU)
    c.setLineWidth(0.65)
    if not is_90:
        c.circle(clx - 7.0, cly, 10.5, fill=0, stroke=1)
        c.circle(clx + 7.0, cly, 10.5, fill=0, stroke=1)
    else:
        rx_p = (rlx + 14.0) if side_door_right else (rrx - 14.0)
        c.circle(rx_p, cly - 7.0, 9.5, fill=0, stroke=1)
        c.circle(rx_p, cly + 7.0, 9.5, fill=0, stroke=1)
    c.setStrokeColor(C_GRY)
    c.setLineWidth(0.45)
    c.setDash(6, 3)
    c.line(clx, oy - wt - 10, clx, oy + D + wt + 10)
    c.line(ox - wt - 10, cly, ox + W + wt + 10, cly)
    c.restoreState()

    # Car Sling Channel & Full Car Guide Rail Assemblies
    ry_1 = cy1 + cdp * 0.25
    ry_2 = cy1 + cdp * 0.75
    if not is_90:
        rl_draw = cx1 - 8.5
        rr_draw = cx1 + cwp + 8.5
        c.saveState()
        c.setStrokeColor(C_BLU)
        c.setLineWidth(0.75)
        c.rect(rl_draw, cly - 4.0, rr_draw - rl_draw, 8.0, fill=0, stroke=1)
        c.restoreState()
        _draw_rail_assembly(c, rl_draw, cly, ox, is_left=True)
        _draw_rail_assembly(c, rr_draw, cly, ox + W, is_left=False)
    else:
        rx_safe = (cx1 - 8.5) if side_door_right else (cx1 + cwp + 8.5)
        wall_safe = ox if side_door_right else (ox + W)
        _draw_rail_assembly(c, rx_safe, ry_1, wall_safe, is_left=side_door_right)
        _draw_rail_assembly(c, rx_safe, ry_2, wall_safe, is_left=side_door_right)

    # Counterweight Assembly + Ropes
    cwt_rear_eff = p["is_cwt_rear"] or is_90
    if cwt_rear_eff:
        cwx1, cwx2 = cx1 + cwp * 0.15, cx1 + cwp * 0.85
        cwy1, cwy2 = oy + D - 26.0, oy + D - 11.0
    else:
        cwx1 = ox + p["cwt_x1"] * sc
        cwx2 = ox + p["cwt_x2"] * sc
        cwy1 = oy + p["cwt_y1"] * sc
        cwy2 = oy + p["cwt_y2"] * sc
    cwcx = (cwx1 + cwx2) / 2.0
    cwcy = (cwy1 + cwy2) / 2.0

    c.saveState()
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.0)
    c.rect(cwx1, cwy1, cwx2 - cwx1, cwy2 - cwy1, fill=1, stroke=1)
    c.setLineWidth(0.5)
    c.rect(cwx1 + 2.2, cwy1 + 2.2, (cwx2 - cwx1) - 4.4, (cwy2 - cwy1) - 4.4, fill=0, stroke=1)
    if cwt_rear_eff:
        for k in range(1, 8):
            fx = cwx1 + (cwx2 - cwx1) * (k / 8.0)
            c.line(fx, cwy1 + 2.2, fx, cwy2 - 2.2)
        c.rect(cwx1 - 5.0, cwcy - 5.5, 10.0, 11.0, fill=1, stroke=1)
        c.rect(cwx2 - 5.0, cwcy - 5.5, 10.0, 11.0, fill=1, stroke=1)
        for bx_r in (cwx1 - 5.0, cwx2 + 5.0):
            c.rect(bx_r - 2.5, cwcy, 5.0, (oy + D) - cwcy, fill=1, stroke=1)
        c.setStrokeColor(C_RED)
        c.setLineWidth(0.6)
        r_x_rope = ((rlx + 14.0) if side_door_right else (rrx - 14.0)) if is_90 else clx
        c.line(r_x_rope - 2.0, cwcy, r_x_rope - 2.0, cly)
        c.line(r_x_rope + 2.0, cwcy, r_x_rope + 2.0, cly)
    else:
        for k in range(1, 8):
            fy = cwy1 + (cwy2 - cwy1) * (k / 8.0)
            c.line(cwx1 + 2.2, fy, cwx2 - 2.2, fy)
        c.rect(cwcx - 5.5, cwy1 - 5.0, 11.0, 10.0, fill=1, stroke=1)
        c.rect(cwcx - 5.5, cwy2 - 5.0, 11.0, 10.0, fill=1, stroke=1)
        w_side = ox if not p.get("is_cwt_right") else (ox + W)
        for by_r in (cwy1 - 5.0, cwy2 + 5.0):
            c.rect(min(w_side, cwcx), by_r - 2.5, abs(cwcx - w_side), 5.0, fill=1, stroke=1)
        c.setStrokeColor(C_RED)
        c.setLineWidth(0.6)
        c.line(cwcx, cly - 2.0, clx, cly - 2.0)
        c.line(cwcx, cly + 2.0, clx, cly + 2.0)
    c.restoreState()

    # Helper for Door Leaf Opening Direction Arrows
    def _arrow_h(x_start, x_end, y_pos):
        c.saveState()
        c.setStrokeColor(C_RED)
        c.setLineWidth(0.6)
        c.line(x_start, y_pos, x_end, y_pos)
        d = 1.0 if x_end > x_start else -1.0
        c.line(x_end, y_pos, x_end - 2.2 * d, y_pos + 1.4)
        c.line(x_end, y_pos, x_end - 2.2 * d, y_pos - 1.4)
        c.restoreState()

    # Detailed Mechanical Doors + Opening Direction Arrows + LOP Call Button Marker
    def draw_h_door(yw_base, yc_base, is_top=False):
        yw = yw_base if is_top else (yw_base - wt)
        c.setFillColor(colors.white)
        c.rect(dx, yw - 0.8, dopp, wt + 1.6, fill=1, stroke=0)
        c.setStrokeColor(C_BLK)
        c.setLineWidth(0.95)
        for jx, jdir in ((dx, -1.0), (dx + dopp, 1.0)):
            p_j = c.beginPath()
            p_j.moveTo(jx + 6.0 * jdir, yw)
            p_j.lineTo(jx, yw + (wt - 4.0 if not is_top else 4.0))
            p_j.lineTo(jx, yw + (wt if not is_top else 0.0))
            p_j.lineTo(jx + 6.0 * jdir, yw + (wt if not is_top else 0.0))
            p_j.close()
            c.drawPath(p_j, fill=1, stroke=1)

        # LOP (Landing Operating Panel / Call Button) Marker on Strike Jamb
        lop_x = (dx + dopp + 9.0) if "Left" in str(p.get("open_dir", "")) else (dx - 11.0)
        lop_y = (yw_base + wt - 1.5) if is_top else (yw_base - wt - 1.5)
        c.setFillColor(C_BLU)
        c.rect(lop_x, lop_y, 3.5, 3.0, fill=1, stroke=0)

        # Landing Door Sill + Dual Leaves
        ld_h = 6.5
        yld = (yw_base - ld_h) if is_top else yw_base
        c.setFillColor(colors.white)
        c.rect(dx - 6.0, yld, dopp + 12.0, ld_h, fill=1, stroke=1)
        c.line(dx, yld + 2.2, dx + dopp, yld + 2.2)
        c.line(dx, yld + 4.4, dx + dopp, yld + 4.4)
        if not p["is_telescopic"] and not p["is_semiauto"]:
            c.line(dx + dopp / 2.0, yld, dx + dopp / 2.0, yld + ld_h)
            _arrow_h(dx + dopp * 0.44, dx + dopp * 0.14, yld + ld_h / 2.0)
            _arrow_h(dx + dopp * 0.56, dx + dopp * 0.86, yld + ld_h / 2.0)
        else:
            if "Left" in str(p.get("open_dir", "")):
                _arrow_h(dx + dopp * 0.78, dx + dopp * 0.22, yld + ld_h / 2.0)
            else:
                _arrow_h(dx + dopp * 0.22, dx + dopp * 0.78, yld + ld_h / 2.0)

        # Running Clearance (35mm) + Car Door Operator Box
        gap_run = 2.4
        cd_h = 7.5
        ycd = (yld - gap_run - cd_h) if is_top else (yld + ld_h + gap_run)
        pl = (dopp * 0.12) if p["is_telescopic"] else (dopp * 0.26)
        pr = (dopp * 0.48) if p["is_telescopic"] else (dopp * 0.26)
        c.setFillColor(colors.white)
        c.rect(dx - pl, ycd, dopp + pl + pr, cd_h, fill=1, stroke=1)
        c.line(dx - pl, ycd + 2.5, dx + dopp + pr, ycd + 2.5)
        c.line(dx - pl, ycd + 5.0, dx + dopp + pr, ycd + 5.0)
        if not p["is_telescopic"] and not p["is_semiauto"]:
            c.line(dx + dopp / 2.0, ycd, dx + dopp / 2.0, ycd + cd_h)
        for rx_r in (dx - pl + 5.0, dx + dopp * 0.35, dx + dopp * 0.65, dx + dopp + pr - 5.0):
            c.circle(rx_r, ycd + cd_h / 2.0, 1.0, fill=0, stroke=1)

        yc_wall = (ycd - 4.0) if is_top else (ycd + cd_h)
        c.setFillColor(colors.white)
        c.rect(dx, min(yc_base, yc_wall), dopp, abs(yc_wall - yc_base) + 4.0, fill=1, stroke=0)
        c.setStrokeColor(C_BLK)
        c.line(dx, min(yc_base, yc_wall), dx, max(yc_base + 4.0, yc_wall + 4.0))
        c.line(dx + dopp, min(yc_base, yc_wall), dx + dopp, max(yc_base + 4.0, yc_wall + 4.0))

    draw_h_door(oy, cy1, False)
    
    if p["is_180"]:
        draw_h_door(oy + D, cy1 + cdp - 4.0, True)
    dy_s = cy1 + (cdp - dopp) / 2.0
    if is_90:
        is_r = side_door_right
        sw_x = (ox + W) if is_r else (ox - wt)
        sc_x = (cx1 + cwp - 4.0) if is_r else cx1
        # Shaft Wall Cutout
        c.setFillColor(colors.white)
        c.rect(sw_x - 0.8, dy_s, wt + 1.6, dopp, fill=1, stroke=0)
        c.setStrokeColor(C_BLK)
        c.setLineWidth(0.95)
        c.line(sw_x, dy_s, sw_x + wt, dy_s)
        c.line(sw_x, dy_s + dopp, sw_x + wt, dy_s + dopp)
        c.rect(sw_x, dy_s - 6.0, wt, 6.0, fill=1, stroke=1)
        c.rect(sw_x, dy_s + dopp, wt, 6.0, fill=1, stroke=1)
        # Landing Door + 35mm Clearance + Car Door
        ld_x = (sw_x - 6.5) if is_r else (sw_x + wt)
        cd_x = (ld_x - 2.4 - 7.5) if is_r else (ld_x + 6.5 + 2.4)
        c.setFillColor(colors.white)
        c.rect(ld_x, dy_s - 5.0, 6.5, dopp + 10.0, fill=1, stroke=1)
        c.line(ld_x + 3.2, dy_s, ld_x + 3.2, dy_s + dopp)
        c.line(ld_x, dy_s + dopp / 2.0, ld_x + 6.5, dy_s + dopp / 2.0)
        c.rect(cd_x, dy_s - dopp * 0.22, 7.5, dopp * 1.44, fill=1, stroke=1)
        c.line(cd_x + 3.8, dy_s - dopp * 0.22, cd_x + 3.8, dy_s + dopp * 1.22)
        c.line(cd_x, dy_s + dopp / 2.0, cd_x + 7.5, dy_s + dopp / 2.0)
        # Connect Car Side Wall to Car Door
        c.setFillColor(colors.white)
        c.rect(min(sc_x, cd_x), dy_s, abs(cd_x - sc_x) + 4.0, dopp, fill=1, stroke=0)
        c.line(min(sc_x, cd_x), dy_s, max(sc_x + 4.0, cd_x + 7.5), dy_s)
        c.line(min(sc_x, cd_x), dy_s + dopp, max(sc_x + 4.0, cd_x + 7.5), dy_s + dopp)

    # Inner Car Dimensions
    _dim_h(c, cx1 + 3.2, cx1 + cwp - 3.2, cy1 + cdp * 0.72, cy1 + cdp * 0.72, cy1 + cdp * 0.72, f"CW {p['cw']}", True, C_RED)
    _dim_v(c, cy1 + 3.2, cy1 + cdp - 3.2, cx1 + cwp * 0.78, cx1 + cwp * 0.78, cx1 + cwp * 0.78, f"CD {p['cd']}", False, C_RED)

    # Top Dimension Chain
    y_t1 = oy + D + wt + 10
    y_t2 = oy + D + wt + 23
    wall_t = 150 if p["is_steel"] else 200
    _dim_h(c, ox - wt, ox, y_t1, oy + D + wt, oy + D, f"{wall_t}", True, C_BLK)
    if is_90:
        _dim_h(c, ox, cwx1, y_t1, oy + D, cwcy, f"{int(round((cwx1 - ox) / sc))}", True, C_BLK)
        _dim_h(c, cwx1, cwx2, y_t1, cwcy, cwcy, f"CW DBG {int(round((cwx2 - cwx1) / sc))}", True, C_BLU)
        _dim_h(c, cwx2, ox + W, y_t1, cwcy, oy + D, f"{int(round((ox + W - cwx2) / sc))}", True, C_BLK)
    else:
        if not cwt_rear_eff and not p.get("is_cwt_right"):
            cwt_mid = (p['cwt_x1'] + p['cwt_x2']) / 2.0
            _dim_h(c, ox, cwcx, y_t1, oy + D, cwy2, f"{int(round(cwt_mid))}", True, C_BLK)
            _dim_h(c, cwcx, rlx, y_t1, cwy2, cly, f"{int(round(p['rl_x'] - cwt_mid))}", True, C_BLK)
        else:
            _dim_h(c, ox, rlx, y_t1, oy + D, cly, f"{p['bkt_l']}", True, C_BLK)
        _dim_h(c, rlx, rrx, y_t1, cly, cly, f"CAR DBG {p['car_dbg']}", True, C_BLK)
        _dim_h(c, rrx, ox + W, y_t1, cly, oy + D, f"{p['bkt_r']}", True, C_BLK)
    _dim_h(c, ox + W, ox + W + wt, y_t1, oy + D, oy + D + wt, f"{wall_t}", True, C_BLK)
    _dim_h(c, ox, clx, y_t2, oy + D, cly, f"CAR CL {int(round(p['car_cx']))}", True, C_BLU)
    # Bottom Dimension Chain
    y_b1 = oy - wt - 10
    y_b2 = oy - wt - 23
    _dim_h(c, ox, dx, y_b1, oy - wt, oy - wt, f"{p['jamb_l']}", False, C_BLK)
    _dim_h(c, dx, dx + dopp, y_b1, oy - wt, oy - wt, f"OPENING {p['dop_w']}", False, C_BLK)
    _dim_h(c, dx + dopp, ox + W, y_b1, oy - wt, oy - wt, f"{p['jamb_r']}", False, C_BLK)
    _dim_h(c, ox, ox + W, y_b2, oy - wt, oy - wt, f"SHAFT WIDTH {p['sw_nom']}", False, C_BLK)

    # Right Dimension Chain (Synchronized with Actual Drawn Geometry)
    x_r1 = ox + W + wt + 10
    x_r2 = ox + W + wt + 23
    fgap_sync = int(round((cy1 - oy) / sc))
    rgap_sync = int(round((oy + D - (cy1 + cdp)) / sc))
    cd_ext_sync = int(round(cdp / sc))
    if is_90 and side_door_right:
        _dim_v(c, oy, dy_s, x_r1, ox + W + wt, ox + W + wt, f"{int(round((dy_s - oy) / sc))}", False, C_BLK)
        _dim_v(c, dy_s, dy_s + dopp, x_r1, ox + W + wt, ox + W + wt, f"SIDE DOOR {p['dop_w']}", False, C_RED)
        _dim_v(c, dy_s + dopp, oy + D, x_r1, ox + W + wt, ox + W + wt, f"{int(round((oy + D - dy_s - dopp) / sc))}", False, C_BLK)
    else:
        _dim_v(c, oy, cy1, x_r1, ox + W, cx1 + cwp, f"{fgap_sync}", False, C_BLK)
        _dim_v(c, cy1, cy1 + cdp, x_r1, cx1 + cwp, cx1 + cwp, f"{cd_ext_sync}", False, C_BLK)
        _dim_v(c, cy1 + cdp, oy + D, x_r1, cx1 + cwp, ox + W, f"{rgap_sync}", False, C_BLK)
    _dim_v(c, oy, oy + D, x_r2, ox + W, ox + W, f"SHAFT DEPTH {p['sd_nom']}", False, C_BLK)

    # Left Dimension Chain (CWT OR 90° Rucksack Rail Spacing)
    x_l1 = ox - wt - 10
    x_l2 = ox - wt - 23
    if is_90 and side_door_right:
        _dim_v(c, oy, ry_1, x_l1, ox, rx_safe, f"{int(round((ry_1 - oy) / sc))}", True, C_BLK)
        _dim_v(c, ry_1, ry_2, x_l1, rx_safe, rx_safe, f"CAR DBG {int(round((ry_2 - ry_1) / sc))}", True, C_BLU)
        _dim_v(c, ry_2, oy + D, x_l1, rx_safe, ox, f"{int(round((oy + D - ry_2) / sc))}", True, C_BLK)
    elif not cwt_rear_eff:
        _dim_v(c, oy, cwy1, x_l1, ox, cwx1, f"{int(round(p['cwt_y1']))}", True, C_BLK)
        _dim_v(c, cwy1, cwy2, x_l1, cwx1, cwx1, f"{p['cwt_dbg']}", True, C_BLK)
        _dim_v(c, cwy2, oy + D, x_l1, cwx1, ox, f"{int(round(p['sd_nom'] - p['cwt_y2']))}", True, C_BLK)
        _dim_v(c, cwy1, cwy2, x_l2, cwx1, cwx1, f"CW DBG {p['cwt_dbg']}", True, C_BLU)

    # Consultant & Factory Compliance Notes Box (SBC 1101 / EN 81-20)
    c.saveState()
    nx, ny, nw, nh = ix + 6, iy + 6, 215, 42
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.6)
    c.rect(nx, ny, nw, nh, fill=1, stroke=1)
    c.setFillColor(C_BLU)
    c.setFont("Helvetica-Bold", 5.2)
    c.drawString(nx + 4, ny + nh - 7.5, "GENERAL ENGINEERING & COMPLIANCE NOTES (SBC 1101 / EN 81-20):")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica", 4.6)
    c.drawString(nx + 4, ny + nh - 14.5, "1. ALL DIMENSIONS IN MM. SHAFT TOLERANCE: +/- 25 MM PLUMB (EN 81-20 CL. 5.2).")
    c.drawString(nx + 4, ny + nh - 20.5, "2. RUNNING CLEARANCE (CAR SILL TO LANDING SILL): 35 MM MAX. LOP ON STRIKE JAMB.")
    c.drawString(nx + 4, ny + nh - 26.5, f"3. CABIN WALLS: 1.5 MM SUS 304 HAIRLINE. ROUGH OPENING: {p['rough_w']} x {p['rough_h']} MM.")
    c.drawString(nx + 4, ny + nh - 32.5, "4. SHAFT VENTILATION >= 1% OF SHAFT AREA & LIFTING HOOKS BY MAIN CONTRACTOR.")
    c.restoreState()
    # Plumb Line & CWT Rail Center Dimensions for Field Technician
    if cwt_rear_eff:
        cwt_r_x1 = cwx1 - 2.0
        cwt_r_x2 = cwx2 + 2.0
        _dim_v(c, cwcy, oy + D, cwt_r_x2 + 12.0, cwt_r_x2, oy + D, f"CWT RAIL Y={int(round((oy + D - cwcy) / sc))}", False, C_RED, fs=4.5)
        _dim_h(c, ox, cwt_r_x1, cwcy - 10.0, ox, cwcy, f"CWT X1={int(round((cwt_r_x1 - ox) / sc))}", False, C_RED, fs=4.5)
    else:
        w_cwt_ref = ox if not p.get("is_cwt_right") else (ox + W)
        _dim_h(c, min(w_cwt_ref, cwcx), max(w_cwt_ref, cwcx), cwy2 + 10.0, w_cwt_ref, cwy2, f"CWT RAIL X={int(round(abs(cwcx - w_cwt_ref) / sc))}", True, C_RED, fs=4.5)

    c.saveState()
    c.setFillAlpha(0.24)
    draw_watermark(c, ox + W / 2.0, oy + D / 2.0)
    c.restoreState()

    draw_vertical_section_page(c, p, lw, lh)
    
    c.showPage()
    c.save()
    return buf.getvalue()

def render_cad_sheet_dxf(p: dict) -> bytes:
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    for name, col in [("WALLS", 7), ("HATCH", 8), ("CAR", 7), ("RAILS", 7), ("CWT", 7), ("DOORS", 7), ("DIMS", 1), ("CENTER", 1)]:

       if name not in doc.layers:
            doc.layers.add(name, color=col)
    if "DIM_ET" not in doc.dimstyles:
        ds = doc.dimstyles.new("DIM_ET")
        ds.dxf.dimtxt = 45
        ds.dxf.dimasz = 35
        ds.dxf.dimgap = 20

    W, D = float(p["sw_nom"]), float(p["sd_nom"])
    wt = 150.0 if p["is_steel"] else 200.0
    msp.add_lwpolyline([(-wt, -wt), (W + wt, -wt), (W + wt, D + wt), (-wt, D + wt)], close=True, dxfattribs={"layer": "WALLS"})
    msp.add_lwpolyline([(0, 0), (W, 0), (W, D), (0, D)], close=True, dxfattribs={"layer": "WALLS"})
    h = msp.add_hatch(color=8, dxfattribs={"layer": "HATCH"})
    h.set_pattern_fill("AR-CONC" if not p["is_steel"] else "ANSI31", scale=12.0 if not p["is_steel"] else 25.0)
    h.paths.add_polyline_path([(-wt, -wt), (W + wt, -wt), (W + wt, D + wt), (-wt, D + wt)], is_closed=True)
    h.paths.add_polyline_path([(0, 0), (W, 0), (W, D), (0, D)], is_closed=True)

    cx1, cy1 = float(p["car_x1"]), float(p["car_y1"])
    cw_o, cd_o = float(p["car_outer_w"]), float(p["car_outer_d"])
    clx, cly = float(p["car_cx"]), float(p["car_cy"])
    msp.add_lwpolyline([(cx1, cy1), (cx1 + cw_o, cy1), (cx1 + cw_o, cy1 + cd_o), (cx1, cy1 + cd_o)], close=True, dxfattribs={"layer": "CAR"})
    msp.add_lwpolyline([(cx1 + 35, cy1 + 35), (cx1 + cw_o - 35, cy1 + 35), (cx1 + cw_o - 35, cy1 + cd_o - 35), (cx1 + 35, cy1 + cd_o - 35)], close=True, dxfattribs={"layer": "CAR"})
    msp.add_circle((clx - 120.0, cly), radius=100.0, dxfattribs={"layer": "CAR"})
    msp.add_circle((clx + 120.0, cly), radius=100.0, dxfattribs={"layer": "CAR"})

    rlx, rrx = float(p["rl_x"]), float(p["rr_x"])
    msp.add_lwpolyline([(0, cly - 40), (rlx - 45, cly - 40), (rlx - 45, cly + 40), (0, cly + 40)], close=True, dxfattribs={"layer": "RAILS"})
    msp.add_lwpolyline([(rrx + 45, cly - 40), (W, cly - 40), (W, cly + 40), (rrx + 45, cly + 40)], close=True, dxfattribs={"layer": "RAILS"})

    cwx1, cwx2 = float(p["cwt_x1"]), float(p["cwt_x2"])
    cwy1, cwy2 = float(p["cwt_y1"]), float(p["cwt_y2"])
    msp.add_lwpolyline([(cwx1, cwy1), (cwx2, cwy1), (cwx2, cwy2), (cwx1, cwy2)], close=True, dxfattribs={"layer": "CWT"})

    dx1, dop = float(p["door_x1"]), float(p["dop_w"])
    msp.add_lwpolyline([(dx1, -wt), (dx1 + dop, -wt), (dx1 + dop, 0), (dx1, 0)], close=True, dxfattribs={"layer": "DOORS"})
    msp.add_linear_dim(base=(W / 2.0, -wt - 280), p1=(0, -wt), p2=(W, -wt), dimstyle="DIM_ET", override={"dimtad": 1}, dxfattribs={"layer": "DIMS"}).render()
    msp.add_linear_dim(base=(W / 2.0, D + wt + 220), p1=(rlx, cly), p2=(rrx, cly), dimstyle="DIM_ET", override={"dimtad": 1}, dxfattribs={"layer": "DIMS"}).render()
    msp.add_linear_dim(base=(W + wt + 280, D / 2.0), p1=(W, 0), p2=(W, D), angle=90, dimstyle="DIM_ET", override={"dimtad": 1}, dxfattribs={"layer": "DIMS"}).render()

    out = io.StringIO()
    doc.write(out)
    return out.getvalue().encode("utf-8")
    
