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
    """Mechanical T-Rail + Rail Clips + Wall L-Bracket + Concrete Anchor Bolts"""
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


def _draw_t_profile(c, cx: float, cy: float, angle: float = 0, scale: float = 1.0, col=C_BLK):
    c.saveState()
    c.translate(cx, cy)
    c.rotate(angle)
    c.scale(scale, scale)
    c.setFillColor(col)
    c.setStrokeColor(col)
    c.rect(-6, -1.2, 12, 2.4, fill=1, stroke=0)
    c.rect(-1.2, -1.2, 2.4, 8.2, fill=1, stroke=0)
    c.restoreState()


def _draw_hatch(c, x: float, y: float, w: float, h: float, is_brick: bool = False):
    c.saveState()
    p = c.beginPath()
    p.rect(x, y, w, h)
    c.clipPath(p, stroke=0)
    c.setStrokeColor(colors.HexColor("#94a3b8"))
    c.setLineWidth(0.35)
    step = 6.0 if is_brick else 5.0
    m = max(w, h) + min(w, h)
    for d in range(-int(h), int(m), int(step)):
        c.line(x + d, y, x + d + h, y + h)
    if not is_brick:
        c.setFillColor(colors.HexColor("#475569"))
        for ix in range(int(x + 4), int(x + w - 2), 11):
            for iy in range(int(y + 4), int(y + h - 2), 11):
                c.line(ix, iy, ix + 2.2, iy + 1.2)
                c.line(ix + 2.2, iy + 1.2, ix + 1.0, iy + 2.6)
                c.line(ix + 1.0, iy + 2.6, ix, iy)
    c.restoreState()


def _dim_h(c, x1: float, x2: float, y_dim: float, y_ext1: float, y_ext2: float, label: str, above: bool = True, col=C_BLK, fs: float = 5.2):
    if abs(x2 - x1) < 1.2:
        return
    c.saveState()
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(0.45)
    sd = 1.0 if above else -1.0
    c.line(x1, y_ext1, x1, y_dim + 3.5 * sd)
    c.line(x2, y_ext2, x2, y_dim + 3.5 * sd)
    c.line(x1, y_dim, x2, y_dim)
    for px in (x1, x2):
        c.line(px - 1.8, y_dim - 1.8, px + 1.8, y_dim + 1.8)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    mx = (x1 + x2) / 2.0
    ty = y_dim + 2.0 if above else y_dim - fs - 1.5
    c.setFillColor(colors.white)
    c.rect(mx - tw / 2.0 - 1.2, ty - 0.5, tw + 2.4, fs + 1.2, fill=1, stroke=0)
    c.setFillColor(col)
    c.drawCentredString(mx, ty, label)
    c.restoreState()


def _dim_v(c, y1: float, y2: float, x_dim: float, x_ext1: float, x_ext2: float, label: str, left: bool = True, col=C_BLK, fs: float = 5.2):
    if abs(y2 - y1) < 1.2:
        return
    c.saveState()
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(0.45)
    sd = -1.0 if left else 1.0
    c.line(x_ext1, y1, x_dim + 3.5 * sd, y1)
    c.line(x_ext2, y2, x_dim + 3.5 * sd, y2)
    c.line(x_dim, y1, x_dim, y2)
    for py in (y1, y2):
        c.line(x_dim - 1.8, py - 1.8, x_dim + 1.8, py + 1.8)
    c.saveState()
    my = (y1 + y2) / 2.0
    c.translate(x_dim + (-2.8 if left else 5.8), my)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    c.setFillColor(colors.white)
    c.rect(-tw / 2.0 - 1.2, -0.5, tw + 2.4, fs + 1.2, fill=1, stroke=0)
    c.setFillColor(col)
    c.drawCentredString(0, 0, label)
    c.restoreState()
    c.restoreState()


def _draw_door_assembly(c, x: float, y: float, w: float, is_center: bool = True, is_left_open: bool = True, panels: int = 2, is_car: bool = False):
    c.saveState()
    h = 5.5 if is_car else 9.0
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.75)
    c.setFillColor(colors.white if is_car else colors.HexColor("#f1f5f9"))
    c.rect(x, y, w, h, fill=1, stroke=1)
    if is_center:
        pw = w / 2.0
        c.rect(x, y + 1.0, pw, h - 2.0, fill=1, stroke=1)
        c.rect(x + pw, y + 1.0, pw, h - 2.0, fill=1, stroke=1)
        ay = y + h / 2.0
        c.setStrokeColor(C_RED)
        c.setLineWidth(0.6)
        c.line(x + pw - 2, ay, x + 3, ay)
        c.line(x + 3, ay, x + 6, ay + 1.8)
        c.line(x + 3, ay, x + 6, ay - 1.8)
        c.line(x + pw + 2, ay, x + w - 3, ay)
        c.line(x + w - 3, ay, x + w - 6, ay + 1.8)
        c.line(x + w - 3, ay, x + w - 6, ay - 1.8)
    else:
        n = max(2, panels)
        pw = w / n
        for idx in range(n):
            c.rect(x + idx * pw, y + 0.8 + idx * 0.4, pw, h - 2.2, fill=1, stroke=1)
        ay = y + h / 2.0
        c.setStrokeColor(C_RED)
        c.setLineWidth(0.6)
        if is_left_open:
            c.line(x + w - 3, ay, x + 3, ay)
            c.line(x + 3, ay, x + 6, ay + 1.8)
            c.line(x + 3, ay, x + 6, ay - 1.8)
        else:
            c.line(x + 3, ay, x + w - 3, ay)
            c.line(x + w - 3, ay, x + w - 6, ay + 1.8)
            c.line(x + w - 3, ay, x + w - 6, ay - 1.8)
    c.restoreState()


def render_cad_sheet_pdf(p: dict) -> bytes:
    buf = io.BytesIO()
    lw, lh = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(lw, lh))

    m, gw = 14, 12
    ix, iy, iw, ih = m + gw, m + gw + 8, lw - 2 * (m + gw), lh - 2 * (m + gw) - 8
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.1)
    c.rect(m, m + 8, lw - 2 * m, lh - 2 * m - 8)
    c.setLineWidth(0.7)
    c.rect(ix, iy, iw, ih)

    # Grid A-G / 1-5
    cols = ["A", "B", "C", "D", "E", "F", "G"]
    cw = iw / len(cols)
    c.setFont("Helvetica-Bold", 6.0)
    c.setFillColor(C_BLK)
    for i, ch in enumerate(cols):
        gx = ix + i * cw
        if i > 0:
            c.line(gx, m + 8, gx, iy)
            c.line(gx, iy + ih, gx, lh - m)
        c.drawCentredString(gx + cw / 2.0, iy - 9.0, ch)
        c.drawCentredString(gx + cw / 2.0, iy + ih + 3.5, ch)

    rows = ["5", "4", "3", "2", "1"]
    rh = ih / len(rows)
    for j, rch in enumerate(rows):
        gy = iy + j * rh
        if j > 0:
            c.line(m, gy, ix, gy)
            c.line(ix + iw, gy, lw - m, gy)
        c.drawCentredString(m + gw / 2.0, gy + rh / 2.0 - 2.2, rch)
        c.drawCentredString(ix + iw + gw / 2.0, gy + rh / 2.0 - 2.2, rch)

    c.setFont("Helvetica", 4.5)
    c.setFillColor(C_GRY)
    c.drawString(m, m - 1, "GENERATED BY ELEVATION TECH ELEVATORS CAD ENGINE (SBC 1101 / EN 81-20 COMPLIANT)")
    c.drawRightString(lw - m, m - 1, f"FILE: {p.get('ref_no', 'ET-2026')}_{p.get('rev', 'R0')}_PLAN.DWG")

    # Right Title Block
    tb_w = 186
    tx, ty, th = ix + iw - tb_w - 4, iy + 4, ih - 8
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.0)
    c.rect(tx, ty, tb_w, th, fill=1, stroke=1)

    def tb_row(y_top: float, h_row: float, l1: str, v1: str = "", split: float = None, l2: str = "", v2: str = ""):
        c.setLineWidth(0.5)
        c.setStrokeColor(C_BLK)
        c.line(tx, y_top - h_row, tx + tb_w, y_top - h_row)
        c.setFillColor(C_GRY)
        c.setFont("Helvetica", 4.9)
        c.drawString(tx + 4, y_top - 6.8, l1)
        if v1 != "":
            c.setFillColor(C_BLK)
            draw_bilingual(c, tx + 4, y_top - 15.5, str(v1), size=6.0, bold=True)
        if split:
            mx = tx + tb_w * split
            c.line(mx, y_top, mx, y_top - h_row)
            c.setFillColor(C_GRY)
            c.setFont("Helvetica", 4.9)
            c.drawString(mx + 4, y_top - 6.8, l2)
            if v2 != "":
                c.setFillColor(C_BLK)
                draw_bilingual(c, mx + 4, y_top - 15.5, str(v2), size=6.0, bold=True)

    y = ty + th
    tb_row(y, 20, "LIFT SCHEME", f"{p.get('wall_type', 'CONC')} | {p.get('sw_nom', 1800)}x{p.get('sd_nom', 1800)} | {p.get('car_w', 1100)}x{p.get('car_d', 1200)}")
    y -= 20
    tb_row(y, 18, "CUSTOMER", str(p.get("client", ""))[:34])
    y -= 18
    tb_row(y, 19, "DATE", datetime.now().strftime("%d/%m/%Y"), 0.36, "PROJECT NAME", str(p.get("project", ""))[:24])
    y -= 19
    tb_row(y, 18, "SHAFT", f"{p.get('sw_nom', 1800)} x {p.get('sd_nom', 1800)} mm (NET {p.get('sw_net', 1750)} x {p.get('sd_net', 1750)})")
    y -= 18
    tb_row(y, 18, "DRIVE TYPE", "MRL Gearless (2:1)")
    y -= 18
    tb_row(y, 18, "CAR FRAME", f"{p.get('sling_type', 'CENTER SLING')} (CAR DBG {p.get('dbg_car', 1380)} mm)")
    y -= 18
    tb_row(y, 18, "LANDING DOOR", f"{p.get('door_short', 'Center 2-Panel')}")
    y -= 18
    tb_row(y, 18, "CAR DOOR", f"{p.get('door_short', 'Center 2-Panel')}")
    y -= 18
    tb_row(y, 18, "DOOR OPENING", f"{p.get('dop_w', 800)} x {p.get('dop_h', 2000)} mm (ROUGH {p.get('rough_w', 950)}x{p.get('rough_h', 2120)})")
    y -= 18
    tb_row(y, 18, "CAR HEIGHT", f"{p.get('car_h', 2200)} mm (INNER {p.get('car_w', 1100)} x {p.get('car_d', 1200)})")
    y -= 18

    # Rail Profiles Row
    c.line(tx, y - 34, tx + tb_w, y - 34)
    mx_r = tx + tb_w * 0.44
    c.line(mx_r, y, mx_r, y - 34)
    c.setFillColor(C_GRY)
    c.setFont("Helvetica", 4.8)
    c.drawString(tx + 4, y - 6.5, "CAR RAIL")
    c.drawString(mx_r + 4, y - 6.5, "CWT RAIL")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica-Bold", 6.0)
    c.drawString(tx + 4, y - 20, str(p.get("car_rail", "T89/B")))
    c.drawString(mx_r + 4, y - 20, str(p.get("cwt_rail", "T50/A")))
    _draw_t_profile(c, tx + 62, y - 24, 0, 0.95)
    _draw_t_profile(c, mx_r + 62, y - 24, 0, 0.85)
    _draw_t_profile(c, mx_r + 86, y - 24, 0, 0.85)
    y -= 34

    tb_row(y, 18, "OVERHEAD", f"{p.get('oh_mm', 3600)} mm", 0.44, "PIT", f"{p.get('pit_mm', 1200)} mm")
    y -= 18
    tb_row(y, 18, "PULLEY DIAMETER", f"Ø {p.get('pulley_d', 400)} mm", 0.44, "CAPACITY", f"{p.get('load_kg', 630)} KG ({p.get('persons', 8)} Pers)")
    y -= 18
    tb_row(y, 18, "MACHINE TYPE", f"GEARLESS - {p.get('stops', 4)} STOPS / {p.get('travel_mm', 9600)} mm")
    y -= 18

    # Logo & Approvals
    dh_box = y - (ty + 70)
    c.line(tx, ty + 70, tx + tb_w, ty + 70)
    lg = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else None
    if lg and dh_box > 26:
        c.drawImage(lg, tx + tb_w / 2.0 - 40, ty + 70 + (dh_box - 50) / 2.0, width=80, height=50, preserveAspectRatio=True, mask="auto")
    y = ty + 70
    tb_row(y, 20, "Sheet No.", "01 / 02", 0.45, "Ref. Drg. No.", f"{p.get('ref_no', 'ET-2026')} ({p.get('rev', 'R0')})")
    y -= 20
    tb_row(y, 23, "Approved by", p.get("status_tag", "FOR APPROVAL"), 0.48, "Designed by", "ENG. BAHAA MANSOUR")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(tx + tb_w / 2.0, ty + 16, "Elevation Tech Elevators Co.")
    c.setFillColor(C_GRY)
    c.setFont("Helvetica", 4.9)
    c.drawCentredString(tx + tb_w / 2.0, ty + 8.5, "Riyadh - Saudi Arabia | EN 81-20 / SBC 1101")
    c.drawCentredString(tx + tb_w / 2.0, ty + 2.5, "Technical Office & Manufacturing Department")

    # Left CAD Viewport
    vx, vy = ix + 10, iy + 10
    vw, vh = tx - vx - 12, ih - 20

    sw_net = float(p.get("sw_net") or p.get("sw_nom") or 1800)
    sd_net = float(p.get("sd_net") or p.get("sd_nom") or 1800)
    is_180 = bool(p.get("is_180", False))
    is_90 = bool(p.get("is_90", False))
    side_door_right = bool(p.get("side_door_right", True))
    cwt_rear_eff = (bool(p.get("cwt_rear_eff", True)) or is_90) and (not is_180)

    pad_l, pad_r, pad_t, pad_b = 58.0, 56.0, 48.0, 68.0
    cad_x, cad_y = vx + pad_l, vy + pad_b
    cad_w, cad_h = max(120.0, vw - pad_l - pad_r), max(120.0, vh - pad_t - pad_b)

    sc = min(cad_w / max(1.0, sw_net), cad_h / max(1.0, sd_net))
    W, D = sw_net * sc, sd_net * sc
    ox = cad_x + (cad_w - W) / 2.0
    oy = cad_y + (cad_h - D) / 2.0 + 18.0
    wt = 15.0
    is_brk = "BRICK" in str(p.get("wall_type", "")).upper()

    # Shaft Walls
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.05)
    c.rect(ox - wt, oy - wt, W + 2 * wt, D + 2 * wt, fill=1, stroke=1)
    _draw_hatch(c, ox - wt, oy - wt, wt, D + 2 * wt, is_brk)
    _draw_hatch(c, ox + W, oy - wt, wt, D + 2 * wt, is_brk)
    _draw_hatch(c, ox, oy - wt, W, wt, is_brk)
    _draw_hatch(c, ox, oy + D, W, wt, is_brk)
    c.setFillColor(colors.white)
    c.rect(ox, oy, W, D, fill=1, stroke=1)

    # Door Cutouts & Panels (Landing Door Flush with Shaft Inner Wall + 30mm Running Clearance)
    dop_w = float(p.get("dop_w") or 800)
    rough_w = float(p.get("rough_w") or (dop_w + 150))
    dw = dop_w * sc
    rw = min(W - 8.0, rough_w * sc)
    is_ctr = "CENTER" in str(p.get("door_short", "CENTER")).upper()
    is_lo = "LEFT" in str(p.get("door_short", "")).upper()
    pnls = 3 if "3" in str(p.get("door_short", "")) else 2

    dx_c = ox + W / 2.0
    if not cwt_rear_eff and not is_90:
        cwt_side_w = (float(p.get("cwt_thick") or 120) + 130.0) * sc
        dx_c = ox + (W - cwt_side_w) / 2.0 if p.get("is_cwt_right") else ox + cwt_side_w + (W - cwt_side_w) / 2.0
    dx1 = max(ox + 6.0, min(ox + W - dw - 6.0, dx_c - dw / 2.0))
    rx1 = max(ox + 2.0, min(ox + W - rw - 2.0, dx_c - rw / 2.0))

    # Front Landing Door Filling Rough Opening (Zero Side Gap) + 30mm Running Clearance
    c.setFillColor(colors.white)
    c.rect(rx1, oy - wt - 0.5, rw, wt + 1.0, fill=1, stroke=0)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.75)
    c.line(rx1, oy - wt, rx1, oy)
    c.line(rx1 + rw, oy - wt, rx1 + rw, oy)
    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.rect(rx1, oy - 9.0, rw, 9.0, fill=1, stroke=1)
    _draw_door_assembly(c, dx1, oy - 9.0, dw, is_ctr, is_lo, pnls, is_car=False)

    if is_180:
        c.setFillColor(colors.white)
        c.rect(rx1, oy + D - 0.5, rw, wt + 1.0, fill=1, stroke=0)
        c.line(rx1, oy + D, rx1, oy + D + wt)
        c.line(rx1 + rw, oy + D, rx1 + rw, oy + D + wt)
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.rect(rx1, oy + D, rw, 9.0, fill=1, stroke=1)
        _draw_door_assembly(c, dx1, oy + D, dw, is_ctr, is_lo, pnls, is_car=False)

    if is_90:
        wx = (ox + W) if side_door_right else ox
        y_90 = oy + D * 0.44 - dw / 2.0
        c.setFillColor(colors.white)
        c.rect(wx - 0.5 if side_door_right else wx - wt - 0.5, oy + D * 0.44 - rw / 2.0, wt + 1.0, rw, fill=1, stroke=0)
        c.saveState()
        c.translate(wx + (9.0 if side_door_right else 0.0), y_90)
        c.rotate(90)
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.rect(0, 0, rw, 9.0, fill=1, stroke=1)
        _draw_door_assembly(c, (rw - dw) / 2.0, 0, dw, is_ctr, is_lo, pnls, is_car=False)
        c.restoreState()

    # Car Cabin + Car Door (30mm Running Clearance Behind Landing Door Sill)
    run_gap = max(3.5, 30.0 * sc)
    cwp = (float(p.get("car_w") or 1100) + 70.0) * sc
    cdp = (float(p.get("car_d") or 1200) + 70.0) * sc
    if is_180:
        cdp = max(cdp, D - 2.0 * (run_gap + 5.5))
    cx1 = max(ox + 16.0, min(ox + W - cwp - 16.0, dx1 + dw / 2.0 - cwp / 2.0))
    if not cwt_rear_eff and not is_90:
        cwt_zone = (float(p.get("cwt_thick") or 120) + 225.0) * sc
        if p.get("is_cwt_right"):
            cx1 = max(ox + 16.0, ox + (W - cwt_zone - cwp) / 2.0)
        else:
            cx1 = min(ox + W - cwp - 16.0, ox + cwt_zone + (W - cwt_zone - cwp) / 2.0)
    cy1 = oy + run_gap + 5.5
    if is_90:
            cx1 = (ox + W - cwp - run_gap - 5.5) if side_door_right else (ox + run_gap + 5.5)

    c.setFillColor(colors.white)
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(1.0)
    c.rect(cx1, cy1, cwp, cdp, fill=1, stroke=1)
    c.setLineWidth(0.55)
    c.rect(cx1 + 3.0, cy1 + 3.0, cwp - 6.0, cdp - 6.0, fill=0, stroke=1)

    # Clear Cabin Wall Cutouts at Door Openings (Architectural CAD Standard)
    c.setFillColor(colors.white)
    c.rect(dx1, cy1 - 0.5, dw, 4.0, fill=1, stroke=0)
    _draw_door_assembly(c, dx1, oy + run_gap, dw, is_ctr, is_lo, pnls, is_car=True)
    if is_180:
        c.setFillColor(colors.white)
        c.rect(dx1, cy1 + cdp - 3.5, dw, 4.0, fill=1, stroke=0)
        _draw_door_assembly(c, dx1, cy1 + cdp, dw, is_ctr, is_lo, pnls, is_car=True)
    if is_90:
        cx_90 = (cx1 + cwp) if side_door_right else (cx1 - 5.5)
        y_90 = oy + D * 0.44 - dw / 2.0
        c.setFillColor(colors.white)
        c.rect((cx1 + cwp - 3.5) if side_door_right else (cx1 - 0.5), y_90, 4.0, dw, fill=1, stroke=0)
        c.saveState()
        c.translate(cx_90 + (5.5 if side_door_right else 0.0), y_90)
        c.rotate(90)
        _draw_door_assembly(c, 0, 0, dw, is_ctr, is_lo, pnls, is_car=True)
        c.restoreState()

    cly = cy1 + cdp / 2.0
    c.setStrokeColor(C_RED)
    c.setLineWidth(0.35)
    c.setDash(4, 2)
    c.line(ox - wt - 4, cly, ox + W + wt + 4, cly)
    c.line(cx1 + cwp / 2.0, oy - wt - 4, cx1 + cwp / 2.0, oy + D + wt + 4)
    c.setDash()

    # Car Sling Channel & Guide Rails (Direct Combined Console on CWT Side)
    rl_draw = cx1 - 6.5
    rr_draw = cx1 + cwp + 6.5
    ry_1 = cy1 + cdp * 0.25
    ry_2 = cy1 + cdp * 0.75
    is_r = bool(p.get("is_cwt_right", True))
    is_side_cwt = (not cwt_rear_eff) and (not is_90)

    if not is_90:
        c.saveState()
        c.setStrokeColor(C_BLU)
        c.setLineWidth(0.75)
        c.rect(rl_draw, cly - 3.5, rr_draw - rl_draw, 7.0, fill=0, stroke=1)
        c.restoreState()
        if is_side_cwt and is_r:
            _draw_rail_assembly(c, rl_draw, cly, ox, is_left=True)
            _draw_rail_assembly(c, rr_draw, cly, rr_draw + 4.5, is_left=False)
        elif is_side_cwt and not is_r:
            _draw_rail_assembly(c, rl_draw, cly, rl_draw - 4.5, is_left=True)
            _draw_rail_assembly(c, rr_draw, cly, ox + W, is_left=False)
        else:
            _draw_rail_assembly(c, rl_draw, cly, ox, is_left=True)
            _draw_rail_assembly(c, rr_draw, cly, ox + W, is_left=False)
    else:
        rx_safe = (cx1 - 6.5) if side_door_right else (cx1 + cwp + 6.5)
        wall_safe = ox if side_door_right else (ox + W)
        c.saveState()
        c.setStrokeColor(C_BLU)
        c.setLineWidth(0.75)
        c.rect(rx_safe - 3.5, ry_1, 7.0, ry_2 - ry_1, fill=0, stroke=1)
        c.restoreState()
        _draw_rail_assembly(c, rx_safe, ry_1, wall_safe, is_left=side_door_right)
        _draw_rail_assembly(c, rx_safe, ry_2, wall_safe, is_left=side_door_right)

    # Counterweight Assembly + Console Brackets
    cwt_w = max(28.0, float(p.get("cwt_w") or 650) * sc)
    cwt_t = max(8.5, float(p.get("cwt_thick") or 120) * sc)
    cwt_dbg_px = float(p.get("dbg_cwt") or 650) * sc

    if cwt_rear_eff:
        cwcx = cx1 + cwp / 2.0
        cwcy = oy + D - 13.0
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.setStrokeColor(C_BLK)
        c.setLineWidth(0.8)
        c.rect(cwcx - cwt_w / 2.0, cwcy - cwt_t / 2.0, cwt_w, cwt_t, fill=1, stroke=1)
        for k in range(1, 5):
            lx = (cwcx - cwt_w / 2.0) + k * (cwt_w / 5.0)
            c.line(lx, cwcy - cwt_t / 2.0, lx, cwcy + cwt_t / 2.0)
        cwx1, cwx2 = cwcx - cwt_dbg_px / 2.0, cwcx + cwt_dbg_px / 2.0
        _draw_t_profile(c, cwx1, cwcy, -90, 0.85, C_BLK)
        _draw_t_profile(c, cwx2, cwcy, 90, 0.85, C_BLK)
        c.setFillColor(C_BLU)
        c.rect(cwx1 - 3.5, cwcy + 3.0, 7.0, (oy + D) - (cwcy + 3.0), fill=1, stroke=1)
        c.rect(cwx2 - 3.5, cwcy + 3.0, 7.0, (oy + D) - (cwcy + 3.0), fill=1, stroke=1)
        _dim_h(c, cwx1, cwx2, oy + D + wt + 8.0, cwcy, cwcy, f"CWT DBG {int(p.get('dbg_cwt') or 650)}", True, C_BLU, fs=4.6)
        _dim_h(c, ox, cwx1, cwcy - 9.0, ox, cwcy, f"CWT X1={int(round((cwx1 - ox) / sc))}", False, C_RED, fs=4.3)
        _dim_v(c, cwcy, oy + D, cwx2 + 12.0, cwx2, oy + D, f"CWT Y={int(round((oy + D - cwcy) / sc))}", False, C_RED, fs=4.3)
    else:
        cwcx = (ox + W - 13.0) if is_r else (ox + 13.0)
        cwcy = cly
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.setStrokeColor(C_BLK)
        c.setLineWidth(0.8)
        c.rect(cwcx - cwt_t / 2.0, cwcy - cwt_w / 2.0, cwt_t, cwt_w, fill=1, stroke=1)
        for k in range(1, 5):
            ly = (cwcy - cwt_w / 2.0) + k * (cwt_w / 5.0)
            c.line(cwcx - cwt_t / 2.0, ly, cwcx + cwt_t / 2.0, ly)
        cwy1, cwy2 = cwcy - cwt_dbg_px / 2.0, cwcy + cwt_dbg_px / 2.0
        _draw_t_profile(c, cwcx, cwy1, 0, 0.85, C_BLK)
        _draw_t_profile(c, cwcx, cwy2, 180, 0.85, C_BLK)
        c.setFillColor(C_BLU)
        bx = (rr_draw + 4.5) if is_r else ox
        bw = (ox + W - bx) if is_r else (rl_draw - 4.5 - ox)
        c.rect(bx, cwy1 - 3.5, bw, 7.0, fill=1, stroke=1)
        c.rect(bx, cwy2 - 3.5, bw, 7.0, fill=1, stroke=1)
        x_tie = (rr_draw + 4.5) if is_r else (rl_draw - 4.5)
        c.rect(x_tie - 1.8, cwy1 - 3.5, 3.6, (cwy2 - cwy1) + 7.0, fill=1, stroke=1)
        _dim_v(c, cwy1, cwy2, (ox + W + wt + 8.0) if is_r else (ox - wt - 8.0), cwcx, cwcx, f"CWT DBG {int(p.get('dbg_cwt') or 650)}", not is_r, C_BLU, fs=4.6)
        w_cwt_ref = (ox + W) if is_r else ox
        _dim_h(c, min(w_cwt_ref, cwcx), max(w_cwt_ref, cwcx), cwy2 + 9.0, w_cwt_ref, cwy2, f"CWT X={int(round(abs(cwcx - w_cwt_ref) / sc))}", True, C_RED, fs=4.3)
        _dim_v(c, oy, cwy1, cwcx + (8.0 if is_r else -8.0), oy, cwcx, f"CWT Y1={int(round((cwy1 - oy) / sc))}", not is_r, C_RED, fs=4.3)

    # Diverting Pulleys & Rope Lines Aligned Horizontally on Car Sling Axis
    c.setStrokeColor(C_BLU)
    c.setLineWidth(0.75)
    c.setFillColor(colors.white)
    if not is_90:
        c.circle(cx1 + 12.0, cly, 5.2, fill=1, stroke=1)
        c.circle(cx1 + cwp - 12.0, cly, 5.2, fill=1, stroke=1)
        c.setStrokeColor(C_RED)
        c.setLineWidth(0.45)
        c.line(cx1 + 12.0, cly - 1.8, cx1 + cwp - 12.0, cly - 1.8)
        c.line(cx1 + 12.0, cly + 1.8, cx1 + cwp - 12.0, cly + 1.8)
    else:
        c.circle(cx1 + cwp / 2.0, cy1 + 12.0, 5.2, fill=1, stroke=1)
        c.circle(cx1 + cwp / 2.0, cy1 + cdp - 12.0, 5.2, fill=1, stroke=1)
        c.setStrokeColor(C_RED)
        c.setLineWidth(0.45)
        c.line(cx1 + cwp / 2.0 - 1.8, cy1 + 12.0, cx1 + cwp / 2.0 - 1.8, cy1 + cdp - 12.0)
        c.line(cx1 + cwp / 2.0 + 1.8, cy1 + 12.0, cx1 + cwp / 2.0 + 1.8, cy1 + cdp - 12.0)

    # Complete Workshop & Site Installation Dimension Chains
    _dim_h(c, cx1 + 3.0, cx1 + cwp - 3.0, cy1 + cdp * 0.34, cx1 + 3.0, cx1 + cwp - 3.0, f"CW {p.get('car_w', 1100)}", True, C_RED, fs=4.8)
    _dim_v(c, cy1 + 3.0, cy1 + cdp - 3.0, cx1 + cwp * 0.64, cy1 + 3.0, cy1 + cdp - 3.0, f"CD {p.get('car_d', 1200)}", False, C_RED, fs=4.8)
    _dim_v(c, oy, cy1, dx1 + dw + 10.0, oy, cy1, "GAP 30", False, C_RED, fs=4.2)

    # Bottom Tiers: Door Jambs + Opening + Net Shaft Width
    y_b1 = oy - wt - 11.0
    y_b2 = oy - wt - 24.0
    _dim_h(c, ox, rx1, y_b1, oy, oy, f"{int(round((rx1 - ox) / sc))}", False, C_BLK, fs=4.8)
    _dim_h(c, dx1, dx1 + dw, y_b1, oy - 9.0, oy - 9.0, f"OPENING {int(dop_w)}", False, C_RED, fs=4.8)
    _dim_h(c, rx1 + rw, ox + W, y_b1, oy, oy, f"{int(round((ox + W - rx1 - rw) / sc))}", False, C_BLK, fs=4.8)
    _dim_h(c, ox, ox + W, y_b2, oy - wt, oy - wt, f"SHAFT WIDTH {int(sw_net)}", False, C_BLK, fs=5.2)

    # Left Tiers: Clearances + Car Outer Depth + Net Shaft Depth
    x_l1 = ox - wt - 11.0
    x_l2 = ox - wt - 24.0
    _dim_v(c, oy, cy1, x_l1, ox, cx1, f"{int(round((cy1 - oy) / sc))}", True, C_BLU, fs=4.6)
    _dim_v(c, cy1, cy1 + cdp, x_l1, cx1, cx1, f"CAR EXT {int(round(cdp / sc))}", True, C_BLK, fs=4.8)
    _dim_v(c, cy1 + cdp, oy + D, x_l1, cx1, ox, f"{int(round((oy + D - cy1 - cdp) / sc))}", True, C_BLU, fs=4.6)
    _dim_v(c, oy, oy + D, x_l2, ox - wt, ox - wt, f"SHAFT DEPTH {int(sd_net)}", True, C_BLK, fs=5.2)

    # Right & Top Tiers: Plumb Line Rail Coordinates & Clearances (All Configurations)
    x_r1 = ox + W + wt + 22.0
    if not is_90:
        _dim_v(c, oy, cly, x_r1, ox + W, ox + W, f"RAIL Y {int(round((cly - oy) / sc))}", False, C_BLU, fs=4.8)
        _dim_v(c, cly, oy + D, x_r1, ox + W, ox + W, f"{int(round((oy + D - cly) / sc))}", False, C_BLK, fs=4.8)
        _dim_h(c, ox, rl_draw, oy + D + wt + 9.0, ox, cly, f"R1={int(round((rl_draw - ox) / sc))}", True, C_RED, fs=4.5)
        _dim_h(c, rl_draw, rr_draw, oy + D + wt + 21.0, cly, cly, f"CAR DBG {p.get('dbg_car', 1380)}", True, C_BLU, fs=5.0)
        _dim_h(c, rr_draw, ox + W, oy + D + wt + 9.0, cly, ox + W, f"R2={int(round((ox + W - rr_draw) / sc))}", True, C_RED, fs=4.5)
    else:
        _dim_v(c, oy, ry_1, x_r1, ox + W, ry_1, f"RY1={int(round((ry_1 - oy) / sc))}", False, C_RED, fs=4.5)
        _dim_v(c, ry_1, ry_2, x_r1, ry_1, ry_2, f"DBG {int(round((ry_2 - ry_1) / sc))}", False, C_BLU, fs=4.8)
        _dim_v(c, ry_2, oy + D, x_r1, ry_2, ox + W, f"RY2={int(round((oy + D - ry_2) / sc))}", False, C_RED, fs=4.5)
        _dim_h(c, ox, rx_safe, oy + D + wt + 21.0, ox, ry_2, f"CAR RAIL X={int(round((rx_safe - ox) / sc))}", True, C_BLU, fs=4.8)
        

    # Compact Compliance Notes Box (Bottom-Left - Zero Overlap with Shaft Dimensions)
    c.saveState()
    nx, ny, nw, nh = ix + 5, iy + 5, 152, 42
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.55)
    c.rect(nx, ny, nw, nh, fill=1, stroke=1)
    c.setFillColor(C_BLU)
    c.setFont("Helvetica-Bold", 4.6)
    c.drawString(nx + 4, ny + nh - 7.0, "ENGINEERING & COMPLIANCE NOTES (SBC 1101):")
    c.setFillColor(C_BLK)
    c.setFont("Helvetica", 4.2)
    c.drawString(nx + 4, ny + nh - 13.5, "• ALL DIMENSIONS IN MM. VERIFY PLUMB BEFORE RAILS.")
    c.drawString(nx + 4, ny + nh - 19.5, "• TOP SLAB HOOK MIN 2000 KG (CAST IN PLACE).")
    c.drawString(nx + 4, ny + nh - 25.5, "• SHAFT VENTILATION >= 1% OF SHAFT AREA (EN 81-20).")
    c.drawString(nx + 4, ny + nh - 31.5, "• POWER SUPPLY: 3-PHASE 380V/60HZ + EARTH <= 4 OHM.")
    c.restoreState()

    # Plumb Line & CWT Rail Center Dimensions
    if cwt_rear_eff:
        cwt_r_x1 = cwx1 - 2.0
        cwt_r_x2 = cwx2 + 2.0
        _dim_v(c, cwcy, oy + D, cwt_r_x2 + 12.0, cwt_r_x2, oy + D, f"CWT Y={int(round((oy + D - cwcy) / sc))}", False, C_RED, fs=4.5)
        _dim_h(c, ox, cwt_r_x1, cwcy - 10.0, ox, cwcy, f"CWT X1={int(round((cwt_r_x1 - ox) / sc))}", False, C_RED, fs=4.5)
    else:
        w_cwt_ref = ox if not p.get("is_cwt_right") else (ox + W)
        _dim_h(c, min(w_cwt_ref, cwcx), max(w_cwt_ref, cwcx), cwy2 + 10.0, w_cwt_ref, cwy2, f"CWT X={int(round(abs(cwcx - w_cwt_ref) / sc))}", True, C_RED, fs=4.5)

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
    msp = doc.modelspace()
    sw = float(p.get("sw_net") or p.get("sw_nom") or 1800)
    sd = float(p.get("sd_net") or p.get("sd_nom") or 1800)
    cw = float(p.get("car_w") or 1100)
    cd = float(p.get("car_d") or 1200)
    wt = 200.0
    msp.add_lwpolyline([(0, 0), (sw, 0), (sw, sd), (0, sd), (0, 0)], dxfattribs={"color": 7})
    msp.add_lwpolyline([(-wt, -wt), (sw + wt, -wt), (sw + wt, sd + wt), (-wt, sd + wt), (-wt, -wt)], dxfattribs={"color": 8})
    cx = (sw - cw) / 2.0
    cy = 150.0
    msp.add_lwpolyline([(cx, cy), (cx + cw, cy), (cx + cw, cy + cd), (cx, cy + cd), (cx, cy)], dxfattribs={"color": 1})
    out = io.StringIO()
    doc.write(out)
    return out.getvalue().encode("utf-8")
    
