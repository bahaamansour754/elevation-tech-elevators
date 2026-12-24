import io
import os
from datetime import datetime
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def _register_ar_font():
    candidates = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        "DejaVuSans.ttf",
    ]
    reg_ok = False
    for path in candidates:
        if os.path.exists(path):
            if "Bold" in path:
                pdfmetrics.registerFont(TTFont("ArFontBold", path))
            else:
                pdfmetrics.registerFont(TTFont("ArFont", path))
                reg_ok = True
    if reg_ok and "ArFontBold" not in pdfmetrics.getRegisteredFontNames():
        for path in candidates:
            if os.path.exists(path) and "Bold" not in path:
                pdfmetrics.registerFont(TTFont("ArFontBold", path))
                break
    return reg_ok


def ar(txt: str) -> str:
    if not txt:
        return ""
    return get_display(arabic_reshaper.reshape(str(txt)))


def _dim_h(c, x1, x2, y, label, col="#0f172a", above=True, ext_y=None):
    c.saveState()
    sc = colors.HexColor(col)
    c.setStrokeColor(sc)
    c.setFillColor(sc)
    c.setLineWidth(0.55)
    if ext_y is not None:
        c.line(x1, ext_y, x1, y + (3 if above else -3))
        c.line(x2, ext_y, x2, y + (3 if above else -3))
    c.line(x1, y, x2, y)
    for px in (x1, x2):
        c.line(px - 2.2, y - 2.2, px + 2.2, y + 2.2)
    c.setFont("Helvetica-Bold", 6.2)
    tw = c.stringWidth(label, "Helvetica-Bold", 6.2)
    mx = (x1 + x2) / 2.0
    ty = y + 3.0 if above else y - 7.5
    c.setFillColor(colors.white)
    c.rect(mx - tw / 2.0 - 1.5, ty - 1.0, tw + 3.0, 7.2, fill=1, stroke=0)
    c.setFillColor(sc)
    c.drawCentredString(mx, ty, label)
    c.restoreState()


def _dim_v(c, y1, y2, x, label, col="#0f172a", left=True, ext_x=None):
    c.saveState()
    sc = colors.HexColor(col)
    c.setStrokeColor(sc)
    c.setFillColor(sc)
    c.setLineWidth(0.55)
    if ext_x is not None:
        c.line(ext_x, y1, x + (-3 if left else 3), y1)
        c.line(ext_x, y2, x + (-3 if left else 3), y2)
    c.line(x, y1, x, y2)
    for py in (y1, y2):
        c.line(x - 2.2, py - 2.2, x + 2.2, py + 2.2)
    c.saveState()
    my = (y1 + y2) / 2.0
    c.translate(x + (-3.5 if left else 7.5), my)
    c.rotate(90)
    c.setFont("Helvetica-Bold", 6.2)
    tw = c.stringWidth(label, "Helvetica-Bold", 6.2)
    c.setFillColor(colors.white)
    c.rect(-tw / 2.0 - 1.5, -1.0, tw + 3.0, 7.2, fill=1, stroke=0)
    c.setFillColor(sc)
    c.drawCentredString(0, 0, label)
    c.restoreState()
    c.restoreState()


def _draw_t_rail(c, cx, cy, scale=1.0, angle=0):
    c.saveState()
    c.translate(cx, cy)
    c.rotate(angle)
    c.scale(scale, scale)
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.5)
    p = c.beginPath()
    p.moveTo(-7, 0)
    p.lineTo(7, 0)
    p.lineTo(7, 2.2)
    p.lineTo(1.6, 2.6)
    p.lineTo(1.6, 12)
    p.lineTo(-1.6, 12)
    p.lineTo(-1.6, 2.6)
    p.lineTo(-7, 2.2)
    p.close()
    c.drawPath(p, fill=1, stroke=1)
    c.restoreState()


def _draw_cad_page(c, lw, lh, p):
    m = 16
    gw = 13
    ix, iy, iw, ih = m + gw, m + gw + 8, lw - 2 * (m + gw), lh - 2 * (m + gw) - 8
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.2)
    c.rect(m, m + 8, lw - 2 * m, lh - 2 * m - 8)
    c.setLineWidth(0.75)
    c.rect(ix, iy, iw, ih)

    cols = ["A", "B", "C", "D", "E", "F", "G"]
    cw_g = iw / len(cols)
    c.setFont("Helvetica-Bold", 6.5)
    for i, ch in enumerate(cols):
        gx = ix + i * cw_g
        if i > 0:
            c.line(gx, m + 8, gx, iy)
            c.line(gx, iy + ih, gx, lh - m)
        c.drawCentredString(gx + cw_g / 2.0, iy - 9.5, ch)
        c.drawCentredString(gx + cw_g / 2.0, iy + ih + 4.0, ch)

    rows = ["5", "4", "3", "2", "1"]
    rh_g = ih / len(rows)
    for j, rch in enumerate(rows):
        gy = iy + j * rh_g
        if j > 0:
            c.line(m, gy, ix, gy)
            c.line(ix + iw, gy, lw - m, gy)
        c.drawCentredString(m + gw / 2.0, gy + rh_g / 2.0 - 2.5, rch)
        c.drawCentredString(ix + iw + gw / 2.0, gy + rh_g / 2.0 - 2.5, rch)

    c.setFont("Helvetica", 5.5)
    c.setFillColor(colors.HexColor("#475569"))
    c.drawString(m, m - 1, f"ELEVATION TECH ELEVATORS CO. (RIYADH) | FILE: {p['ref_no']}_{p['rev']}.DWG | SCALE 1:20 (MM)")
    c.drawRightString(lw - m, m - 1, "ALL DIMENSIONS IN MILLIMETERS (MM) - DO NOT SCALE DRAWING")

    tb_w = 185
    tx, ty, th = ix + iw - tb_w - 5, iy + 5, ih - 10
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.0)
    c.rect(tx, ty, tb_w, th, fill=1, stroke=1)

    def cell(y_top, h_r, l1, v1="", sp=None, l2="", v2=""):
        c.setLineWidth(0.55)
        c.line(tx, y_top - h_r, tx + tb_w, y_top - h_r)
        c.setFillColor(colors.HexColor("#334155"))
        c.setFont("Helvetica", 5.2)
        c.drawString(tx + 4, y_top - 7.5, l1)
        if v1 != "":
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont("Helvetica-Bold", 6.5)
            c.drawString(tx + 4, y_top - 16.5, str(v1))
        if sp:
            mx = tx + tb_w * sp
            c.line(mx, y_top, mx, y_top - h_r)
            c.setFillColor(colors.HexColor("#334155"))
            c.setFont("Helvetica", 5.2)
            c.drawString(mx + 4, y_top - 7.5, l2)
            if v2 != "":
                c.setFillColor(colors.HexColor("#0f172a"))
                c.setFont("Helvetica-Bold", 6.5)
                c.drawString(mx + 4, y_top - 16.5, str(v2))

    y = ty + th
    scheme = f"{'STEEL' if p['is_steel'] else 'CONC'} {p['sw_nom']}.{p['sd_nom']}.{p['cw']}.{p['cd']}"
    cell(y, 22, "LIFT SCHEME NAME", scheme)
    y -= 22
    cell(y, 20, "CUSTOMER", str(p["client"])[:32])
    y -= 20
    cell(y, 21, "DATE", datetime.now().strftime("%d/%m/%Y"), 0.38, "PROJECT", str(p["project"])[:22])
    y -= 21
    cell(y, 19, "SHAFT NOMINAL / NET", f"{p['sw_nom']}x{p['sd_nom']} (NET {p['sw_net']}x{p['sd_net']})")
    y -= 19
    cell(y, 19, "DRIVE & ROPING", p["drive_sys"])
    y -= 19
    cell(y, 19, "CAR FRAME / DBG", f"CENTER SLING (DBG {p['car_dbg']} mm)")
    y -= 19
    cell(y, 19, "DOOR TYPE", f"{p['door_type']} ({p['open_dir']})")
    y -= 19
    cell(y, 19, "DOOR / ROUGH OP", f"{p['dop_w']}x{p['dop_h']} (ROUGH {p['rough_w']}x{p['rough_h']})")
    y -= 19
    cell(y, 19, "CAR INNER / HEIGHT", f"{p['cw']} x {p['cd']} x {p['car_h']} mm")
    y -= 19

    rh = 40
    c.line(tx, y - rh, tx + tb_w, y - rh)
    mx1, mx2 = tx + tb_w * 0.37, tx + tb_w * 0.74
    c.line(mx1, y, mx1, y - rh)
    c.line(mx2, y, mx2, y - rh)
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica-Bold", 5.2)
    c.drawString(tx + 4, y - 8, "CAR RAIL")
    c.drawString(mx1 + 4, y - 8, "CW RAIL")
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 6.0)
    c.drawString(tx + 4, y - 35, p["car_rail_spec"].split()[0])
    c.drawString(mx1 + 4, y - 35, p["cwt_rail_spec"].split()[0])
    _draw_t_rail(c, tx + (mx1 - tx) / 2.0, y - 24, 1.05, 0)
    _draw_t_rail(c, mx1 + (mx2 - mx1) / 2.0, y - 24, 0.9, 0)
    _draw_t_rail(c, mx2 + (tx + tb_w - mx2) / 2.0, y - 23, 1.25, 0)
    c.setFont("Helvetica", 4.5)
    c.drawCentredString(mx2 + (tx + tb_w - mx2) / 2.0, y - 35, "ISO 7465")
    y -= rh

    cell(y, 19, "CAPACITY / SPEED", f"{p['load_kg']} KG ({p['persons']}P) - {p['speed']}")
    y -= 19
    cell(y, 19, "OVER HEAD (OH)", f"{p['oh_mm']} mm", 0.48, "PIT DEPTH", f"{p['pit_mm']} mm")
    y -= 19
    cell(y, 19, "STOPS / TRAVEL", f"{p['stops']} STOPS / {p['travel_mm']} mm")
    y -= 19

    logo_h = y - (ty + 72)
    c.line(tx, ty + 72, tx + tb_w, ty + 72)
    lg = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else None
    if lg and logo_h > 26:
        c.drawImage(lg, tx + tb_w / 2.0 - 25, ty + 72 + (logo_h - 32) / 2.0, width=50, height=32, preserveAspectRatio=True, mask="auto")
    else:
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.setFont("Helvetica-Bold", 11)
        c.drawCentredString(tx + tb_w / 2.0, ty + 72 + logo_h / 2.0 - 4, "ELEVATION TECH")

    y = ty + 72
    cell(y, 22, "SHEET NO.", "02 / 03", 0.45, "REF / REV", f"{p['ref_no']} ({p['rev']})")
    y -= 22
    cell(y, 24, "STATUS", p["status_tag"], 0.48, "DESIGNED BY", "ENG. BAHAA MANSOUR")
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(tx + tb_w / 2.0, ty + 15, "Elevation Tech Elevators Co.")
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica", 5.2)
    c.drawCentredString(tx + tb_w / 2.0, ty + 8.0, "Riyadh - Saudi Arabia | EN 81-20 / SBC 1101")
    c.drawCentredString(tx + tb_w / 2.0, ty + 2.5, "Technical Office & Manufacturing Department")

    cad_x, cad_y = ix + 6, iy + 6
    cad_w, cad_h = tx - cad_x - 8, ih - 12
    sw, sd = float(p["sw_nom"]), float(p["sd_nom"])
    sc = min((cad_w - 130.0) / max(1.0, sw), (cad_h - 115.0) / max(1.0, sd))
    W, D = sw * sc, sd * sc
    ox = cad_x + (cad_w - W) / 2.0 + 10.0
    oy = cad_y + (cad_h - D) / 2.0
    wt = 11 if p["is_steel"] else 15

    c.saveState()
    c.setFillColor(colors.HexColor("#f1f5f9"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.2)
    c.rect(ox - wt, oy - wt, W + 2 * wt, D + 2 * wt, fill=1, stroke=1)
    if p["is_steel"]:
        c.setFillColor(colors.HexColor("#1e3a8a"))
        for sx in (ox - wt, ox + W):
            for sy in (oy - wt, oy + D):
                c.rect(sx, sy, wt, wt, fill=1, stroke=1)
    else:
        c.setStrokeColor(colors.HexColor("#475569"))
        c.setLineWidth(0.45)
        for gx in range(int(ox - wt + 5), int(ox + W + wt - 5), 14):
