import io
import os
from datetime import datetime
import ezdxf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors


def _draw_t_rail_pdf(c, cx, cy, scale=1.0, angle=0):
    c.saveState()
    c.translate(cx, cy)
    c.rotate(angle)
    c.scale(scale, scale)
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.5)
    p = c.beginPath()
    p.moveTo(-7.5, 0)
    p.lineTo(7.5, 0)
    p.lineTo(7.5, 2.2)
    p.lineTo(1.6, 2.7)
    p.lineTo(1.6, 13.0)
    p.lineTo(-1.6, 13.0)
    p.lineTo(-1.6, 2.7)
    p.lineTo(-7.5, 2.2)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    c.restoreState()


def _dim_h_pdf(c, x1, x2, y, label, col="#0f172a", above=True, ext1=None, ext2=None, fs=5.6):
    if abs(x2 - x1) < 1.0:
        return
    c.saveState()
    sc = colors.HexColor(col)
    c.setStrokeColor(sc)
    c.setFillColor(sc)
    c.setLineWidth(0.48)
    s_dir = 1 if above else -1
    if ext1 is not None:
        c.line(x1, ext1, x1, y + 3.0 * s_dir)
    if ext2 is not None:
        c.line(x2, ext2, x2, y + 3.0 * s_dir)
    c.line(x1, y, x2, y)
    for px in (x1, x2):
        c.line(px - 1.8, y - 1.8, px + 1.8, y + 1.8)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    mx = (x1 + x2) / 2.0
    ty = y + 2.4 if above else y - fs - 1.6
    c.setFillColor(colors.white)
    c.rect(mx - tw / 2.0 - 1.2, ty - 0.8, tw + 2.4, fs + 1.4, fill=1, stroke=0)
    c.setFillColor(sc)
    c.drawCentredString(mx, ty, label)
    c.restoreState()


def _dim_v_pdf(c, y1, y2, x, label, col="#0f172a", left=True, ext1=None, ext2=None, fs=5.6):
    if abs(y2 - y1) < 1.0:
        return
    c.saveState()
    sc = colors.HexColor(col)
    c.setStrokeColor(sc)
    c.setFillColor(sc)
    c.setLineWidth(0.48)
    s_dir = -1 if left else 1
    if ext1 is not None:
        c.line(ext1, y1, x + 3.0 * s_dir, y1)
    if ext2 is not None:
        c.line(ext2, y2, x + 3.0 * s_dir, y2)
    c.line(x, y1, x, y2)
    for py in (y1, y2):
        c.line(x - 1.8, py - 1.8, x + 1.8, py + 1.8)
    c.saveState()
    my = (y1 + y2) / 2.0
    c.translate(x + (-2.8 if left else 6.2), my)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    c.setFillColor(colors.white)
    c.rect(-tw / 2.0 - 1.2, -0.8, tw + 2.4, fs + 1.4, fill=1, stroke=0)
    c.setFillColor(sc)
    c.drawCentredString(0, 0, label)
    c.restoreState()
    c.restoreState()


def render_cad_sheet_pdf(p: dict) -> bytes:
    buf = io.BytesIO()
    lw, lh = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(lw, lh))

    # 1. Outer Frame & Grid (A-G / 1-5)
    m = 14
    gw = 12
    ix, iy, iw, ih = m + gw, m + gw + 8, lw - 2 * (m + gw), lh - 2 * (m + gw) - 8
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.15)
    c.rect(m, m + 8, lw - 2 * m, lh - 2 * m - 8)
    c.setLineWidth(0.75)
    c.rect(ix, iy, iw, ih)

    cols = ["A", "B", "C", "D", "E", "F", "G"]
    cw_g = iw / len(cols)
    c.setFont("Helvetica-Bold", 6.2)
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

    c.setFont("Helvetica", 4.8)
    c.setFillColor(colors.HexColor("#334155"))
    c.drawString(m, m - 1, "THIS DRAWING AND DESIGN IS THE PROPERTY OF ELEVATION TECH ELEVATORS CO. MUST NOT BE COPIED WITHOUT WRITTEN PERMISSION.")
    c.drawRightString(lw - m, m - 1, f"FILE: {p['ref_no']}{p['rev']}{p['sw_nom']}x{p['sd_nom']}.DWG | SCALE 1:20 (MM)")

    # 2. Right Title Block (EUF Standard Layout)
    tb_w = 186
    tx, ty, th = ix + iw - tb_w - 4, iy + 4, ih - 8
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.0)
    c.rect(tx, ty, tb_w, th, fill=1, stroke=1)

    def tb_row(y_top, h_r, l1, v1="", sp=None, l2="", v2=""):
        c.setLineWidth(0.55)
        c.line(tx, y_top - h_r, tx + tb_w, y_top - h_r)
        c.setFillColor(colors.HexColor("#334155"))
        c.setFont("Helvetica", 5.0)
        c.drawString(tx + 4, y_top - 7.0, l1)
        if v1 != "":
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont("Helvetica-Bold", 6.4)
            c.drawString(tx + 4, y_top - 16.0, str(v1))
        if sp:
            mx = tx + tb_w * sp
            c.line(mx, y_top, mx, y_top - h_r)
            c.setFillColor(colors.HexColor("#334155"))
            c.setFont("Helvetica", 5.0)
            c.drawString(mx + 4, y_top - 7.0, l2)
            if v2 != "":
                c.setFillColor(colors.HexColor("#0f172a"))
                c.setFont("Helvetica-Bold", 6.4)
                c.drawString(mx + 4, y_top - 16.0, str(v2))

    y = ty + th
    scheme = f"{'STEEL' if p['is_steel'] else 'CONC'} {p['sw_nom']}.{p['sd_nom']}.{p['cw']}.{p['cd']}"
    tb_row(y, 21, "LIFT SCHEME NAME", scheme)
    y -= 21
    tb_row(y, 19, "CUSTOMER", str(p["client"])[:34])
    y -= 19
    tb_row(y, 20, "DATE", datetime.now().strftime("%d/%m/%Y"), 0.36, "PROJECT NAME", str(p["project"])[:24])
    y -= 20
    tb_row(y, 19, "SHAFT (NOMINAL / NET)", f"{p['sw_nom']} x {p['sd_nom']} mm (NET {p['sw_net']} x {p['sd_net']})")
    y -= 19
    tb_row(y, 19, "ROPING & DRIVE", p["drive_sys"])
    y -= 19
    tb_row(y, 19, "CAR FRAME / DBG", f"CENTER SLING (CAR DBG {p['car_dbg']} mm)")
    y -= 19
    tb_row(y, 19, "DOOR TYPE", f"{p['door_type']} ({p['open_dir']})")
    y -= 19
    tb_row(y, 19, "DOOR SIZE / ROUGH OP", f"{p['dop_w']} x {p['dop_h']} mm (ROUGH {p['rough_w']} x {p['rough_h']})")
    y -= 19
    tb_row(y, 19, "CAR INNER / HEIGHT", f"{p['cw']} x {p['cd']} x {p['car_h']} mm")
    y -= 19

    # Rail Profiles Row
    rh = 40
    c.line(tx, y - rh, tx + tb_w, y - rh)
    mx1, mx2 = tx + tb_w * 0.37, tx + tb_w * 0.74
    c.line(mx1, y, mx1, y - rh)
    c.line(mx2, y, mx2, y - rh)
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica-Bold", 5.0)
    c.drawString(tx + 4, y - 7.5, "CAR RAIL")
    c.drawString(mx1 + 4, y - 7.5, "CW RAIL")
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 5.8)
    c.drawString(tx + 4, y - 35.5, p["car_rail_spec"])
    c.drawString(mx1 + 4, y - 35.5, p["cwt_rail_spec"])
    _draw_t_rail_pdf(c, tx + (mx1 - tx) / 2.0, y - 24, 1.0, 0)
    _draw_t_rail_pdf(c, mx1 + (mx2 - mx1) / 2.0, y - 24, 0.88, 0)
    _draw_t_rail_pdf(c, mx2 + (tx + tb_w - mx2) / 2.0, y - 23, 1.2, 0)
    c.setFont("Helvetica", 4.5)
    c.drawCentredString(mx2 + (tx + tb_w - mx2) / 2.0, y - 35.5, "B - H - K")
    y -= rh

    tb_row(y, 19, "TRACTION SHEAVE / PULLEY", "D=400 mm", 0.50, "CAPACITY / SPEED", f"{p['load_kg']} KG • {p['speed']}")
    y -= 19
    tb_row(y, 19, "OVER HEAD (OH)", f"{p['oh_mm']} mm", 0.50, "PIT DEPTH", f"{p['pit_mm']} mm")
    y -= 19
    tb_row(y, 19, "MACHINE TYPE / STOPS", f"GEARLESS • {p['stops']} STOPS / {p['travel_mm']} mm")
    y -= 19

    # Logo Box
    logo_h = y - (ty + 72)
    c.line(tx, ty + 72, tx + tb_w, ty + 72)
    lg = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else None
    if lg and logo_h > 26:
        c.drawImage(lg, tx + tb_w / 2.0 - 28, ty + 72 + (logo_h - 36) / 2.0, width=56, height=36, preserveAspectRatio=True, mask="auto")
    else:
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.setFont("Helvetica-Bold", 12)
        c.drawCentredString(tx + tb_w / 2.0, ty + 72 + logo_h / 2.0 - 4, "ELEVATION TECH")

    y = ty + 72
    tb_row(y, 21, "SHEET NO.", "01 / 01", 0.45, "REF. DRG. NO.", f"{p['ref_no']} ({p['rev']})")
    y -= 21
    tb_row(y, 24, "APPROVED BY", p["status_tag"], 0.48, "DESIGNED BY", "ENG. BAHAA MANSOUR")
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 7.2)
    c.drawCentredString(tx + tb_w / 2.0, ty + 16, "Elevation Tech Elevators Co.")
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica", 5.0)
    c.drawCentredString(tx + tb_w / 2.0, ty + 8.5, "Riyadh - Saudi Arabia | EN 81-20 / SBC 1101")
    c.drawCentredString(tx + tb_w / 2.0, ty + 2.5, "Technical Office & Manufacturing Department")
    # 3. Left CAD Plan Viewport (Exact Coordinate Mapping)
    cad_x, cad_y = ix + 6, iy + 6
    cad_w, cad_h = tx - cad_x - 8, ih - 12
    sw, sd = float(p["sw_nom"]), float(p["sd_nom"])
    sc = min((cad_w - 135.0) / max(1.0, sw), (cad_h - 115.0) / max(1.0, sd))
    W, D = sw * sc, sd * sc
    ox = cad_x + (cad_w - W) / 2.0 + 12.0
    oy = cad_y + (cad_h - D) / 2.0
    wt = 11.0 if p["is_steel"] else 15.0

    # Shaft Walls + Concrete / Steel Detail
    c.saveState()
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.1)
    c.rect(ox - wt, oy - wt, W + 2 * wt, D + 2 * wt, fill=1, stroke=1)
    if p["is_steel"]:
        c.setFillColor(colors.HexColor("#1e3a8a"))
        for sx in (ox - wt, ox + W):
            for sy in (oy - wt, oy + D):
                c.rect(sx, sy, wt, wt, fill=1, stroke=1)
    else:
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setFillColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.4)
        for gx in range(int(ox - wt + 6), int(ox + W + wt - 6), 16):
            for gy in (oy - wt + 4, oy + D + 4):
                c.line(gx, gy, gx + 4.5, gy + 5.0)
                c.line(gx + 4.5, gy + 5.0, gx + 6.5, gy + 1.5)
                c.line(gx + 6.5, gy + 1.5, gx, gy)
                c.circle(gx + 10, gy + 4.5, 0.5, fill=1, stroke=0)
        for gy in range(int(oy + 6), int(oy + D - 6), 16):
            for gx in (ox - wt + 4, ox + W + 4):
                c.line(gx, gy, gx + 4.5, gy + 5.0)
                c.line(gx + 4.5, gy + 5.0, gx + 6.5, gy + 1.5)
                c.line(gx + 6.5, gy + 1.5, gx, gy)
    c.setFillColor(colors.white)
    c.setLineWidth(1.1)
    c.rect(ox, oy, W, D, fill=1, stroke=1)
    c.restoreState()

    # Car Body, Double Wall, Rear Handrail, Sling & Guide Shoes
    cx1 = ox + p["car_x1"] * sc
    cy1 = oy + p["car_y1"] * sc
    cwp = p["car_outer_w"] * sc
    cdp = p["car_outer_d"] * sc
    clx = ox + p["car_cx"] * sc
    cly = oy + p["car_cy"] * sc

    c.saveState()
    # Car Sling Channel
    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.75)
    c.rect(cx1 - 6.5, cly - 6.5, cwp + 13.0, 13.0, fill=1, stroke=1)
    c.line(cx1 - 6.5, cly - 3.5, cx1 + cwp + 6.5, cly - 3.5)
    c.line(cx1 - 6.5, cly + 3.5, cx1 + cwp + 6.5, cly + 3.5)

    # Car Outer & Inner Box
    c.setFillColor(colors.white)
    c.setLineWidth(1.15)
    c.rect(cx1, cy1, cwp, cdp, fill=1, stroke=1)
    c.setLineWidth(0.55)
    c.rect(cx1 + 3.5, cy1 + 3.5, cwp - 7.0, cdp - 7.0, fill=0, stroke=1)
    # Rear Handrail
    c.line(cx1 + 12, cy1 + cdp - 6.5, cx1 + cwp - 12, cy1 + cdp - 6.5)

    # Pulley & Centerlines
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(0.6)
    c.circle(clx, cly, 10.0, fill=0, stroke=1)
    c.setStrokeColor(colors.HexColor("#dc2626"))
    c.setLineWidth(0.45)
    c.setDash(5, 3)
    c.line(clx, oy - wt - 8, clx, oy + D + wt + 8)
    c.line(ox - wt - 8, cly, ox + W + wt + 8, cly)
    c.restoreState()

    # Car Guide Rails & Brackets
    rlx = ox + p["rl_x"] * sc
    rrx = ox + p["rr_x"] * sc
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.6)
    c.rect(ox, cly - 3.0, max(3.0, rlx - ox - 3.0), 6.0, fill=1, stroke=1)
    c.rect(rrx + 3.0, cly - 3.0, max(3.0, (ox + W) - (rrx + 3.0)), 6.0, fill=1, stroke=1)
    _draw_t_rail_pdf(c, rlx - 3.0, cly, 0.85, -90)
    _draw_t_rail_pdf(c, rrx + 3.0, cly, 0.85, 90)

    # Detailed Counterweight with Filler Plates & Ropes
    cwx1 = ox + p["cwt_x1"] * sc
    cwx2 = ox + p["cwt_x2"] * sc
    cwy1 = oy + p["cwt_y1"] * sc
    cwy2 = oy + p["cwt_y2"] * sc
    c.saveState()
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.95)
    c.rect(cwx1, cwy1, cwx2 - cwx1, cwy2 - cwy1, fill=1, stroke=1)
    c.setLineWidth(0.45)
    c.rect(cwx1 + 1.8, cwy1 + 1.8, (cwx2 - cwx1) - 3.6, (cwy2 - cwy1) - 3.6, fill=0, stroke=1)
    if p["is_cwt_rear"]:
        cwcy = (cwy1 + cwy2) / 2.0
        for k in range(1, 6):
            fx = cwx1 + (cwx2 - cwx1) * (k / 6.0)
            c.line(fx, cwy1 + 1.8, fx, cwy2 - 1.8)
        _draw_t_rail_pdf(c, cwx1 - 3.0, cwcy, 0.72, -90)
        _draw_t_rail_pdf(c, cwx2 + 3.0, cwcy, 0.72, 90)
    else:
        cwcx = (cwx1 + cwx2) / 2.0
        for k in range(1, 6):
            fy = cwy1 + (cwy2 - cwy1) * (k / 6.0)
            c.line(cwx1 + 1.8, fy, cwx2 - 1.8, fy)
        _draw_t_rail_pdf(c, cwcx, cwy1 - 3.0, 0.72, 0)
        _draw_t_rail_pdf(c, cwcx, cwy2 + 3.0, 0.72, 180)
        c.setStrokeColor(colors.HexColor("#dc2626"))
        c.setLineWidth(0.55)
        c.line(cwcx, cly - 1.5, clx, cly - 1.5)
        c.line(cwcx, cly + 1.5, clx, cly + 1.5)
    c.restoreState()

    # Detailed Landing & Car Doors (Sills + Leaves + Operator + Architraves)
    def draw_detailed_door(yw_base, is_top=False):
        dx = ox + p["door_x1"] * sc
        dopp = p["dop_w"] * sc
        yw = yw_base if is_top else yw_base - wt
        c.setFillColor(colors.white)
        c.rect(dx, yw, dopp, wt, fill=1, stroke=0)
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(0.75)
        c.line(dx, yw, dx, yw + wt)
        c.line(dx + dopp, yw, dx + dopp, yw + wt)
        # Landing Door Sill & Leaves
        yld = (yw_base + 1.0) if is_top else (yw_base - 5.5)
        c.setFillColor(colors.HexColor("#fef2f2"))
        c.setStrokeColor(colors.HexColor("#dc2626"))
        c.rect(dx, yld, dopp, 4.5, fill=1, stroke=1)
        if not p["is_telescopic"] and not p["is_semiauto"]:
            c.line(dx + dopp / 2.0, yld, dx + dopp / 2.0, yld + 4.5)
        # Car Door & Operator Box
        ycd = (cy1 + cdp + 1.0) if is_top else (cy1 - 6.0)
        pl = (dopp * 0.1) if p["is_telescopic"] else (dopp * 0.25)
        pr = (dopp * 0.45) if p["is_telescopic"] else (dopp * 0.25)
        c.setFillColor(colors.HexColor("#e0f2fe"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.rect(dx - pl, ycd, dopp + pl + pr, 5.0, fill=1, stroke=1)

    draw_detailed_door(oy, False)
    if p["is_180"]:
        draw_detailed_door(oy + D, True)

    # Inner Car Dimensions
    _dim_h_pdf(c, cx1 + 3.5, cx1 + cwp - 3.5, cy1 + cdp * 0.72, f"CW {p['cw']}", "#dc2626", True)
    _dim_v_pdf(c, cy1 + 3.5, cy1 + cdp - 3.5, cx1 + cwp * 0.78, f"CD {p['cd']}", "#dc2626", False)

    # Top Dimension Chains (Exact Extension Lines)
    y_t1 = oy + D + wt + 10
    y_t2 = oy + D + wt + 23
    _dim_h_pdf(c, ox, rlx, y_t1, f"{p['bkt_l']}", "#1e3a8a", True, oy + D, cly)
    _dim_h_pdf(c, rlx, rrx, y_t1, f"CAR DBG {p['car_dbg']}", "#1e3a8a", True, cly, cly)
    _dim_h_pdf(c, rrx, ox + W, y_t1, f"{p['bkt_r']}", "#1e3a8a", True, cly, oy + D)
    _dim_h_pdf(c, ox, clx, y_t2, f"CAR CL {int(round(p['car_cx']))}", "#0284c7", True, oy + D, cly)

    # Bottom Dimension Chains
    sxd = ox + p["door_x1"] * sc
    dopp = p["dop_w"] * sc
    y_b1 = oy - wt - 10
    y_b2 = oy - wt - 23
    _dim_h_pdf(c, ox, sxd, y_b1, f"{p['jamb_l']}", "#0f172a", False, oy - wt, oy - wt)
    _dim_h_pdf(c, sxd, sxd + dopp, y_b1, f"OPENING {p['dop_w']}", "#dc2626", False, oy - wt, oy - wt)
    _dim_h_pdf(c, sxd + dopp, ox + W, y_b1, f"{p['jamb_r']}", "#0f172a", False, oy - wt, oy - wt)
    _dim_h_pdf(c, ox, ox + W, y_b2, f"SHAFT WIDTH {p['sw_nom']}", "#0284c7", False, oy - wt, oy - wt)

    # Right Dimension Chains
    x_r1 = ox + W + wt + 10
    x_r2 = ox + W + wt + 23
    _dim_v_pdf(c, oy, cy1, x_r1, f"{p['fgap']}", "#475569", False, ox + W, cx1 + cwp)
    _dim_v_pdf(c, cy1, cy1 + cdp, x_r1, f"{p['car_outer_d']}", "#0f172a", False, cx1 + cwp, cx1 + cwp)
    _dim_v_pdf(c, cy1 + cdp, oy + D, x_r1, f"{p['rgap']}", "#475569", False, cx1 + cwp, ox + W)
    _dim_v_pdf(c, oy, oy + D, x_r2, f"SHAFT DEPTH {p['sd_nom']}", "#0284c7", False, ox + W, ox + W)

    # Left Dimension Chains (CWT DBG)
    if not p["is_cwt_rear"]:
        x_l1 = ox - wt - 10
        _dim_v_pdf(c, cwy1, cwy2, x_l1, f"CW DBG {p['cwt_dbg']}", "#1e3a8a", True, cwx1, cwx1)

    c.showPage()
    c.save()
    return buf.getvalue()


def render_cad_sheet_dxf(p: dict) -> bytes:
    doc = ezdxf.new("R2010")
    doc.units = ezdxf.units.MM
    msp = doc.modelspace()
    for name, col in [("WALLS", 7), ("HATCH", 8), ("CAR", 3), ("RAILS", 1), ("CWT", 4), ("DOORS", 2), ("DIMS", 5), ("TEXT", 7)]:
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
    msp.add_circle((clx, cly), radius=120.0, dxfattribs={"layer": "CAR"})

    rlx, rrx = float(p["rl_x"]), float(p["rr_x"])
    msp.add_lwpolyline([(0, cly - 35), (rlx - 45, cly - 35), (rlx - 45, cly + 35), (0, cly + 35)], close=True, dxfattribs={"layer": "RAILS"})
    msp.add_lwpolyline([(rrx + 45, cly - 35), (W, cly - 35), (W, cly + 35), (rrx + 45, cly + 35)], close=True, dxfattribs={"layer": "RAILS"})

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
  
