import io
import os
from datetime import datetime
import ezdxf
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors

C_BLK = colors.HexColor("#0f172a")
C_GRY = colors.HexColor("#64748b")
C_LGT = colors.HexColor("#94a3b8")
C_RED = colors.HexColor("#dc2626")
C_BLU = colors.HexColor("#1e3a8a")

def _t_rail(c, cx, cy, s=1.0, ang=0):
    c.saveState()
    c.translate(cx, cy)
    c.rotate(ang)
    c.scale(s, s)
    c.setFillColor(C_BLK)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.45)
    p = c.beginPath()
    p.moveTo(-7.5, 0)
    p.lineTo(7.5, 0)
    p.lineTo(7.5, 2.0)
    p.lineTo(1.5, 2.5)
    p.lineTo(1.5, 13.0)
    p.lineTo(-1.5, 13.0)
    p.lineTo(-1.5, 2.5)
    p.lineTo(-7.5, 2.0)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    c.restoreState()

def _dim_h(c, x1, x2, y_dim, y_ext1, y_ext2, label, above=True, col=C_RED, fs=5.4):
    if abs(x2 - x1) < 1.2:
        return
    c.saveState()
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(0.42)
    sd = 1.0 if above else -1.0
    c.line(x1, y_ext1, x1, y_dim + 3.2 * sd)
    c.line(x2, y_ext2, x2, y_dim + 3.2 * sd)
    c.line(x1, y_dim, x2, y_dim)
    for px in (x1, x2):
        c.line(px - 1.6, y_dim - 1.6, px + 1.6, y_dim + 1.6)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    mx = (x1 + x2) / 2.0
    ty = y_dim + 2.2 if above else y_dim - fs - 1.4
    c.setFillColor(colors.white)
    c.rect(mx - tw / 2.0 - 1.2, ty - 0.6, tw + 2.4, fs + 1.2, fill=1, stroke=0)
    c.setFillColor(col)
    c.drawCentredString(mx, ty, label)
    c.restoreState()

def _dim_v(c, y1, y2, x_dim, x_ext1, x_ext2, label, left=True, col=C_RED, fs=5.4):
    if abs(y2 - y1) < 1.2:
        return
    c.saveState()
    c.setStrokeColor(col)
    c.setFillColor(col)
    c.setLineWidth(0.42)
    sd = -1.0 if left else 1.0
    c.line(x_ext1, y1, x_dim + 3.2 * sd, y1)
    c.line(x_ext2, y2, x_dim + 3.2 * sd, y2)
    c.line(x_dim, y1, x_dim, y2)
    for py in (y1, y2):
        c.line(x_dim - 1.6, py - 1.6, x_dim + 1.6, py + 1.6)
    c.saveState()
    my = (y1 + y2) / 2.0
    c.translate(x_dim + (-2.6 if left else 5.8), my)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    tw = c.stringWidth(label, "Helvetica-Bold", fs)
    c.setFillColor(colors.white)
    c.rect(-tw / 2.0 - 1.2, -0.6, tw + 2.4, fs + 1.2, fill=1, stroke=0)
    c.setFillColor(col)
    c.drawCentredString(0, 0, label)
    c.restoreState()
    c.restoreState()

def render_cad_sheet_pdf(p: dict) -> bytes:
    buf = io.BytesIO()
    lw, lh = landscape(A4)
    c = canvas.Canvas(buf, pagesize=(lw, lh))

    # 1. Outer Frame & Grid (A-G / 1-5)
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

    c.setFont("Helvetica", 4.6)
    c.setFillColor(C_GRY)
    c.drawString(m, m - 1, "THIS DRAWING AND DESIGN IS THE PROPERTY OF ELEVATION TECH ELEVATORS CO. MUST NOT BE COPIED WITHOUT WRITTEN PERMISSION.")
    c.drawRightString(lw - m, m - 1, f"FILE: {p['ref_no']}{p['rev']}{p['sw_nom']}x{p['sd_nom']}.DWG | SCALE 1:20 (MM)")

    # 2. Title Block (Pure CAD Grid)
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
            c.setFont("Helvetica-Bold", 6.3)
            c.drawString(tx + 4, y_top - 15.6, str(v1))
        if sp:
            mx = tx + tb_w * sp
            c.line(mx, y_top, mx, y_top - h_r)
            c.setFillColor(C_GRY)
            c.setFont("Helvetica", 4.9)
            c.drawString(mx + 4, y_top - 6.8, l2)
            if v2 != "":
                c.setFillColor(C_BLK)
                c.setFont("Helvetica-Bold", 6.3)
                c.drawString(mx + 4, y_top - 15.6, str(v2))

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
    tb_row(y, 18, "CAR FRAME", f"CENTER SLING (DBG {p['car_dbg']} mm)")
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
    _t_rail(c, tx + (mx1 - tx) / 2.0, y - 24, 1.0, 0)
    _t_rail(c, mx1 + (mx2 - mx1) / 2.0, y - 24, 0.88, 0)
    _t_rail(c, mx2 + (tx + tb_w - mx2) / 2.0, y - 23, 1.2, 0)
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
    # 3. Left CAD Viewport (Pure Black/Red/Grey Engineering Lineweights)
    cad_x, cad_y = ix + 6, iy + 6
    cad_w, cad_h = tx - cad_x - 8, ih - 12
    sw, sd = float(p["sw_nom"]), float(p["sd_nom"])
    sc = min((cad_w - 135.0) / max(1.0, sw), (cad_h - 115.0) / max(1.0, sd))
    W, D = sw * sc, sd * sc
    ox = cad_x + (cad_w - W) / 2.0 + 12.0
    oy = cad_y + (cad_h - D) / 2.0
    wt = 11.0 if p["is_steel"] else 15.0

    # Shaft Walls (Double Line + Architectural Concrete Hatch)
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
        c.setStrokeColor(C_LGT)
        c.setFillColor(C_LGT)
        c.setLineWidth(0.35)
        for gx in range(int(ox - wt + 6), int(ox + W + wt - 6), 18):
            for gy in (oy - wt + 4, oy + D + 4):
                c.line(gx, gy, gx + 4.0, gy + 4.5)
                c.line(gx + 4.0, gy + 4.5, gx + 6.0, gy + 1.5)
                c.line(gx + 6.0, gy + 1.5, gx, gy)
                c.circle(gx + 10, gy + 4.5, 0.45, fill=1, stroke=0)
        for gy in range(int(oy + 6), int(oy + D - 6), 18):
            for gx in (ox - wt + 4, ox + W + 4):
                c.line(gx, gy, gx + 4.0, gy + 4.5)
                c.line(gx + 4.0, gy + 4.5, gx + 6.0, gy + 1.5)
                c.line(gx + 6.0, gy + 1.5, gx, gy)
    c.setFillColor(colors.white)
    c.setLineWidth(1.1)
    c.rect(ox, oy, W, D, fill=1, stroke=1)
    c.restoreState()

    # Car Body, Sling, Guide Shoes & Centerlines
    cx1 = ox + p["car_x1"] * sc
    cy1 = oy + p["car_y1"] * sc
    cwp = p["car_outer_w"] * sc
    cdp = p["car_outer_d"] * sc
    clx = ox + p["car_cx"] * sc
    cly = oy + p["car_cy"] * sc
    rlx = ox + p["rl_x"] * sc
    rrx = ox + p["rr_x"] * sc

    c.saveState()
    # Car Sling U-Channel spanning rail to rail
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.75)
    c.rect(rlx - 4.0, cly - 5.5, (rrx - rlx) + 8.0, 11.0, fill=1, stroke=1)
    c.line(rlx - 4.0, cly - 2.8, rrx + 4.0, cly - 2.8)
    c.line(rlx - 4.0, cly + 2.8, rrx + 4.0, cly + 2.8)

    # Guide Shoes wrapping Car Rails
    c.setFillColor(colors.white)
    c.rect(rlx - 4.5, cly - 7.5, 9.0, 15.0, fill=1, stroke=1)
    c.rect(rrx - 4.5, cly - 7.5, 9.0, 15.0, fill=1, stroke=1)

    # Car Cabin Walls (Double Line) + Rear Handrail
    c.setFillColor(colors.white)
    c.setLineWidth(1.1)
    c.rect(cx1, cy1, cwp, cdp, fill=1, stroke=1)
    c.setLineWidth(0.55)
    c.rect(cx1 + 3.2, cy1 + 3.2, cwp - 6.4, cdp - 6.4, fill=0, stroke=1)
    c.line(cx1 + 10, cy1 + cdp - 6.0, cx1 + cwp - 10, cy1 + cdp - 6.0)

    # Pulley & Red Centerlines
    c.setStrokeColor(C_GRY)
    c.setLineWidth(0.55)
    c.circle(clx, cly, 10.0, fill=0, stroke=1)
    c.circle(clx, cly, 7.5, fill=0, stroke=1)
    c.setStrokeColor(C_RED)
    c.setLineWidth(0.4)
    c.setDash(5, 3)
    c.line(clx, oy - wt - 10, clx, oy + D + wt + 10)
    c.line(ox - wt - 10, cly, ox + W + wt + 10, cly)
    c.restoreState()

    # Car Rail Brackets & T-Rails
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.6)
    c.rect(ox, cly - 3.0, max(2.0, rlx - ox - 3.0), 6.0, fill=1, stroke=1)
    c.rect(rrx + 3.0, cly - 3.0, max(2.0, (ox + W) - (rrx + 3.0)), 6.0, fill=1, stroke=1)
    _t_rail(c, rlx - 3.0, cly, 0.85, -90)
    _t_rail(c, rrx + 3.0, cly, 0.85, 90)

    # Counterweight Assembly (Frame + Fillers + Guide Shoes + Rails + Ropes)
    cwx1 = ox + p["cwt_x1"] * sc
    cwx2 = ox + p["cwt_x2"] * sc
    cwy1 = oy + p["cwt_y1"] * sc
    cwy2 = oy + p["cwt_y2"] * sc
    c.saveState()
    c.setFillColor(colors.white)
    c.setStrokeColor(C_BLK)
    c.setLineWidth(0.95)
    c.rect(cwx1, cwy1, cwx2 - cwx1, cwy2 - cwy1, fill=1, stroke=1)
    c.setLineWidth(0.45)
    c.rect(cwx1 + 1.8, cwy1 + 1.8, (cwx2 - cwx1) - 3.6, (cwy2 - cwy1) - 3.6, fill=0, stroke=1)
    if p["is_cwt_rear"]:
        cwcy = (cwy1 + cwy2) / 2.0
        for k in range(1, 7):
            fx = cwx1 + (cwx2 - cwx1) * (k / 7.0)
            c.line(fx, cwy1 + 1.8, fx, cwy2 - 1.8)
        _t_rail(c, cwx1 - 3.0, cwcy, 0.72, -90)
        _t_rail(c, cwx2 + 3.0, cwcy, 0.72, 90)
    else:
        cwcx = (cwx1 + cwx2) / 2.0
        for k in range(1, 7):
            fy = cwy1 + (cwy2 - cwy1) * (k / 7.0)
            c.line(cwx1 + 1.8, fy, cwx2 - 1.8, fy)
        c.rect(cwcx - 4.0, cwy1 - 4.0, 8.0, 8.0, fill=1, stroke=1)
        c.rect(cwcx - 4.0, cwy2 - 4.0, 8.0, 8.0, fill=1, stroke=1)
        _t_rail(c, cwcx, cwy1 - 3.0, 0.72, 0)
        _t_rail(c, cwcx, cwy2 + 3.0, 0.72, 180)
        c.setStrokeColor(C_RED)
        c.setLineWidth(0.5)
        c.line(cwcx, cly - 1.5, clx, cly - 1.5)
        c.line(cwcx, cly + 1.5, clx, cly + 1.5)
    c.restoreState()

    # Pure CAD Door Assembly (Sills + Leaves + Operator)
    def draw_cad_door(yw_base, is_top=False):
        dx = ox + p["door_x1"] * sc
        dopp = p["dop_w"] * sc
        yw = yw_base if is_top else yw_base - wt
        c.setFillColor(colors.white)
        c.rect(dx, yw, dopp, wt, fill=1, stroke=0)
        c.setStrokeColor(C_BLK)
        c.setLineWidth(0.75)
        c.line(dx, yw, dx, yw + wt)
        c.line(dx + dopp, yw, dx + dopp, yw + wt)
        # Landing Sill & Leaves
        yld = (yw_base + 0.8) if is_top else (yw_base - 5.2)
        c.rect(dx, yld, dopp, 4.4, fill=1, stroke=1)
        c.line(dx, yld + 2.2, dx + dopp, yld + 2.2)
        if not p["is_telescopic"] and not p["is_semiauto"]:
            c.line(dx + dopp / 2.0, yld, dx + dopp / 2.0, yld + 4.4)
        # Car Door & Operator Header
        ycd = (cy1 + cdp + 0.8) if is_top else (cy1 - 5.5)
        pl = (dopp * 0.1) if p["is_telescopic"] else (dopp * 0.25)
        pr = (dopp * 0.45) if p["is_telescopic"] else (dopp * 0.25)
        c.rect(dx - pl, ycd, dopp + pl + pr, 4.7, fill=1, stroke=1)
        c.line(dx - pl, ycd + 2.35, dx + dopp + pr, ycd + 2.35)

    draw_cad_door(oy, False)
    if p["is_180"]:
        draw_cad_door(oy + D, True)

    # Inner Car Dimensions
    _dim_h(c, cx1 + 3.2, cx1 + cwp - 3.2, cy1 + cdp * 0.72, cy1 + cdp * 0.72, cy1 + cdp * 0.72, f"CW {p['cw']}", True, C_RED)
    _dim_v(c, cy1 + 3.2, cy1 + cdp - 3.2, cx1 + cwp * 0.78, cx1 + cwp * 0.78, cx1 + cwp * 0.78, f"CD {p['cd']}", False, C_RED)

    # Top Dimension Chain (Extension lines anchored to exact points)
    y_t1 = oy + D + wt + 10
    y_t2 = oy + D + wt + 23
    _dim_h(c, ox, rlx, y_t1, oy + D, cly, f"{p['bkt_l']}", True, C_RED)
    _dim_h(c, rlx, rrx, y_t1, cly, cly, f"CAR DBG {p['car_dbg']}", True, C_RED)
    _dim_h(c, rrx, ox + W, y_t1, cly, oy + D, f"{p['bkt_r']}", True, C_RED)
    _dim_h(c, ox, clx, y_t2, oy + D, cly, f"CAR CL {int(round(p['car_cx']))}", True, C_BLU)

    # Bottom Dimension Chain (Anchored to Jambs & Door Opening)
    sxd = ox + p["door_x1"] * sc
    dopp = p["dop_w"] * sc
    y_b1 = oy - wt - 10
    y_b2 = oy - wt - 23
    _dim_h(c, ox, sxd, y_b1, oy - wt, oy - wt, f"{p['jamb_l']}", False, C_RED)
    _dim_h(c, sxd, sxd + dopp, y_b1, oy - wt, oy - wt, f"OPENING {p['dop_w']}", False, C_RED)
    _dim_h(c, sxd + dopp, ox + W, y_b1, oy - wt, oy - wt, f"{p['jamb_r']}", False, C_RED)
    _dim_h(c, ox, ox + W, y_b2, oy - wt, oy - wt, f"SHAFT WIDTH {p['sw_nom']}", False, C_BLU)

    # Right Dimension Chain (Anchored to Inner Wall & Car Outer Edges)
    x_r1 = ox + W + wt + 10
    x_r2 = ox + W + wt + 23
    _dim_v(c, oy, cy1, x_r1, ox + W, cx1 + cwp, f"{p['fgap']}", False, C_RED)
    _dim_v(c, cy1, cy1 + cdp, x_r1, cx1 + cwp, cx1 + cwp, f"{p['car_outer_d']}", False, C_RED)
    _dim_v(c, cy1 + cdp, oy + D, x_r1, cx1 + cwp, ox + W, f"{p['rgap']}", False, C_RED)
    _dim_v(c, oy, oy + D, x_r2, ox + W, ox + W, f"SHAFT DEPTH {p['sd_nom']}", False, C_BLU)

    # Left Dimension Chain (Anchored to CWT Rail Centers)
    if not p["is_cwt_rear"]:
        x_l1 = ox - wt - 10
        _dim_v(c, cwy1, cwy2, x_l1, cwx1, cwx1, f"CW DBG {p['cwt_dbg']}", True, C_RED)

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
    msp.add_linear_dim(base=(W + wt + 280, D / 2.0), p1=(W, 0), p2=(W, D), angle=90, dimstyle="DIM_ET", override={"dimtad": 1}, dxfattribs={"layer": "DIMS"}).render()

    out = io.StringIO()
    doc.write(out)
    return out.getvalue().encode("utf-8")
    
