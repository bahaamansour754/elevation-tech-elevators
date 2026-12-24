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
            for gy in (oy - wt + 4, oy + D + 4):
                c.line(gx, gy, gx + 4, gy + 5)
                c.line(gx + 4, gy + 5, gx + 6, gy + 1.5)
                c.line(gx + 6, gy + 1.5, gx, gy)
    c.setFillColor(colors.white)
    c.setLineWidth(1.1)
    c.rect(ox, oy, W, D, fill=1, stroke=1)
    c.restoreState()

    cx1 = ox + p["car_x1"] * sc
    cy1 = oy + p["car_y1"] * sc
    cwp = p["car_outer_w"] * sc
    cdp = p["car_outer_d"] * sc
    clx = ox + p["car_cx"] * sc
    cly = oy + p["car_cy"] * sc

    c.saveState()
    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.rect(cx1 - 6, cly - 6, cwp + 12, 12, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setLineWidth(1.2)
    c.rect(cx1, cy1, cwp, cdp, fill=1, stroke=1)
    c.setLineWidth(0.6)
    c.rect(cx1 + 3.5, cy1 + 3.5, cwp - 7, cdp - 7, fill=0, stroke=1)
    c.setStrokeColor(colors.HexColor("#dc2626"))
    c.setLineWidth(0.45)
    c.setDash(5, 3)
    c.line(clx, oy - wt - 6, clx, oy + D + wt + 6)
    c.line(ox - wt - 6, cly, ox + W + wt + 6, cly)
    c.restoreState()

    _dim_h(c, cx1 + 3.5, cx1 + cwp - 3.5, cy1 + cdp * 0.72, f"CW {p['cw']}", "#dc2626", True)
    _dim_v(c, cy1 + 3.5, cy1 + cdp - 3.5, cx1 + cwp * 0.78, f"CD {p['cd']}", "#dc2626", False)

    rlx = ox + p["rl_x"] * sc
    rrx = ox + p["rr_x"] * sc
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.rect(ox, cly - 3, max(3, rlx - ox - 3), 6, fill=1, stroke=1)
    c.rect(rrx + 3, cly - 3, max(3, (ox + W) - (rrx + 3)), 6, fill=1, stroke=1)
    _draw_t_rail(c, rlx - 3, cly, 0.85, -90)
    _draw_t_rail(c, rrx + 3, cly, 0.85, 90)

    cwx1 = ox + p["cwt_x1"] * sc
    cwx2 = ox + p["cwt_x2"] * sc
    cwy1 = oy + p["cwt_y1"] * sc
    cwy2 = oy + p["cwt_y2"] * sc
    c.setFillColor(colors.white)
    c.setLineWidth(1.0)
    c.rect(cwx1, cwy1, cwx2 - cwx1, cwy2 - cwy1, fill=1, stroke=1)
    if p["is_cwt_rear"]:
        cwcy = (cwy1 + cwy2) / 2.0
        _draw_t_rail(c, cwx1 - 3, cwcy, 0.7, -90)
        _draw_t_rail(c, cwx2 + 3, cwcy, 0.7, 90)
    else:
        cwcx = (cwx1 + cwx2) / 2.0
        _draw_t_rail(c, cwcx, cwy1 - 3, 0.7, 0)
        _draw_t_rail(c, cwcx, cwy2 + 3, 0.7, 180)
        c.setStrokeColor(colors.HexColor("#dc2626"))
        c.setLineWidth(0.6)
        c.line(cwcx, cly, clx, cly)

    def draw_door_pdf(yw_base, is_top=False):
        dx = ox + p["door_x1"] * sc
        dopp = p["dop_w"] * sc
        yw = yw_base if is_top else yw_base - wt
        c.setFillColor(colors.white)
        c.rect(dx, yw, dopp, wt, fill=1, stroke=0)
        yld = (yw_base + 1) if is_top else (yw_base - 6)
        c.setFillColor(colors.HexColor("#f59e0b" if p["is_semiauto"] else "#dc2626"))
        c.rect(dx, yld, dopp, 4.5, fill=1, stroke=1)
        ycd = (cy1 + cdp + 1) if is_top else (cy1 - 6)
        pl = (dopp * 0.1) if p["is_telescopic"] else (dopp * 0.25)
        pr = (dopp * 0.45) if p["is_telescopic"] else (dopp * 0.25)
        c.setFillColor(colors.HexColor("#0284c7"))
        c.rect(dx - pl, ycd, dopp + pl + pr, 4.5, fill=1, stroke=1)

    draw_door_pdf(oy, False)
    if p["is_180"]:
        draw_door_pdf(oy + D, True)

    _dim_h(c, ox, rlx, oy + D + wt + 10, f"BKT {p['bkt_l']}", "#1e3a8a", True, oy + D)
    _dim_h(c, rlx, rrx, oy + D + wt + 10, f"CAR DBG {p['car_dbg']}", "#1e3a8a", True, oy + D)
    _dim_h(c, rrx, ox + W, oy + D + wt + 10, f"BKT {p['bkt_r']}", "#1e3a8a", True, oy + D)
    _dim_h(c, ox, clx, oy + D + wt + 24, f"CAR CL {int(round(p['car_cx']))} mm", "#0284c7", True, oy + D)

    sxd = ox + p["door_x1"] * sc
    dopp = p["dop_w"] * sc
    _dim_h(c, ox, sxd, oy - wt - 10, f"{p['jamb_l']}", "#0f172a", False, oy - wt)
    _dim_h(c, sxd, sxd + dopp, oy - wt - 10, f"OPENING {p['dop_w']}", "#dc2626", False)
    _dim_h(c, sxd + dopp, ox + W, oy - wt - 10, f"{p['jamb_r']}", "#0f172a", False, oy - wt)
    _dim_h(c, ox, ox + W, oy - wt - 24, f"SHAFT WIDTH {p['sw_nom']} mm", "#0284c7", False, oy - wt)

    _dim_v(c, oy, cy1, ox + W + wt + 10, f"{p['fgap']}", "#475569", False, ox + W)
    _dim_v(c, cy1, cy1 + cdp, ox + W + wt + 10, f"OUTER {p['car_outer_d']}", "#0f172a", False, cx1 + cwp)
    _dim_v(c, cy1 + cdp, oy + D, ox + W + wt + 10, f"{p['rgap']}", "#475569", False, ox + W)
    _dim_v(c, oy, oy + D, ox + W + wt + 24, f"SHAFT DEPTH {p['sd_nom']} mm", "#0284c7", False, ox + W)


def build_pdf_bytes(p: dict) -> bytes:
    _register_ar_font()
    f_reg = "ArFont" if "ArFont" in pdfmetrics.getRegisteredFontNames() else "Helvetica"
    f_bld = "ArFontBold" if "ArFontBold" in pdfmetrics.getRegisteredFontNames() else "Helvetica-Bold"

    buf = io.BytesIO()
    c = canvas.Canvas(buf, pagesize=A4)
    pw, ph = A4

    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(0, ph - 78, pw, 78, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont(f_bld, 15)
    c.drawRightString(pw - 32, ph - 34, ar("شركة إيليفيشن تك للمصاعد - المكتب الفني والتصنيع"))
    c.setFont(f_reg, 9.5)
    c.drawRightString(pw - 32, ph - 54, ar("تقرير المواصفات الفنية واشتراطات تجهيز البئر للمقاول (الرياض - المملكة العربية السعودية)"))
    c.setFont("Helvetica-Bold", 9)
    c.drawString(32, ph - 34, f"REF: {p['ref_no']} | {p['rev']}")
    c.drawString(32, ph - 54, datetime.now().strftime("%d/%m/%Y"))

    y = ph - 105
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bld, 11.5)
    c.drawRightString(pw - 32, y, ar("أولاً: ملخص المقاسات والمواصفات الهندسية المعتمدة"))
    y -= 16

    rows_p1 = [
        ("اسم العميل / المشروع", f"{p['client']} - {p['project']}"),
        ("نوع البئر والمقاس الإنشائي", f"{p['shaft_mat']} | {p['sw_nom']} x {p['sd_nom']} mm (الصافي: {p['sw_net']} x {p['sd_net']} mm)"),
        ("مقاس الكابينة الداخلي", f"{p['cw']} x {p['cd']} x {p['car_h']} mm (المساحة: {p['car_area_m2']} m2)"),
        ("الحمولة والسرعة ونظام الجر", f"{p['load_kg']} KG ({p['persons']} أشخاص) | {p['speed']} | {p['drive_sys']}"),
        ("الوقفات والارتفاعات", f"{p['stops']} وقفات | المشوار: {p['travel_mm']} mm | الحفرة: {p['pit_mm']} mm | العلوي: {p['oh_mm']} mm"),
        ("الأبواب والفتحة الإنشائية", f"{p['door_type']} ({p['dop_w']} x {p['dop_h']} mm) | الفتحة الخام: {p['rough_w']} x {p['rough_h']} mm"),
        ("السكك وثقل الموازنة", f"كابينة: {p['car_rail_spec']} (DBG {p['car_dbg']} mm) | ثقل: {p['cwt_rail_spec']} ({p['cwt_pos']})"),
    ]
    for k_ar, v_txt in rows_p1:
        c.setFillColor(colors.HexColor("#f8fafc"))
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.rect(32, y - 20, pw - 64, 20, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bld, 8.8)
        c.drawRightString(pw - 40, y - 14, ar(k_ar))
        c.setFont(f_reg, 8.8)
        c.drawString(40, y - 14, ar(v_txt))
        y -= 20

    y -= 20
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bld, 11.5)
    c.drawRightString(pw - 32, y, ar("ثانياً: اشتراطات المقاول المدني والكهربائي (كود البناء السعودي SBC 1101)"))
    y -= 18
    notes = [
        "1. يجب أن يكون البئر خرسانة مسلحة أو هيكل حديدي شاقولي تماماً وبزاوية قائمة، مع عزل الحفرة مائياً بالكامل.",
        "2. توفير خطاف رفع (Lifting Hook) في سقف البئر يتحمل 2000 كجم، وفتحة تهوية علوية لا تقل عن 1% من مساحة البئر.",
        "3. توفير مصدر كهرباء ثلاثي الأوجه (380V - 400V / 3-Phase / 60Hz) مع قاطع رئيسي وأرضي مستقل أقل من 4 أوم.",
        "4. تجهيز تجويف عتبات الأبواب (Sill Recess) بعمق 40 مم ومراعاة منسوب التشطيب المعماري (FFL) قبل التركيب.",
        "5. توفير نظام الإرجاع الآلي للطوارئ (ARD) وربط إشارة إنذار الحريق حسب اشتراطات الدفاع المدني بالرياض.",
    ]
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont(f_reg, 9.0)
    for line in notes:
        c.drawRightString(pw - 36, y, ar(line))
        y -= 17

    if p["warnings"]:
        y -= 12
        c.setFillColor(colors.HexColor("#991b1b"))
        c.setFont(f_bld, 10)
        c.drawRightString(pw - 32, y, ar("تنبيهات المراجعة الهندسية:"))
        y -= 15
        c.setFont(f_reg, 8.8)
        for w in p["warnings"]:
            c.drawRightString(pw - 36, y, ar(f"- {w}"))
            y -= 14

    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.line(32, 75, pw - 32, 75)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_bld, 9.5)
    c.drawRightString(pw - 36, 55, ar("إعداد واعتماد المكتب الفني: م. بهاء منصور"))
    c.drawString(36, 55, ar("اعتماد العميل / الاستشاري: ............................"))
    c.showPage()

    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    _draw_cad_page(c, lw, lh, p)
    c.showPage()

    c.setPageSize(A4)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(0, ph - 58, pw, 58, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont(f_bld, 13)
    c.drawRightString(pw - 32, ph - 36, ar("المقطع الرأسي للبئر وجدول تقطيع المصنع والكميات (BOM Cut-List)"))

    vx, vy, vw, vh = 42, 340, 175, 410
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.2)
    c.rect(vx, vy, vw, vh)
    tot_h = max(1, p["total_h"])
    pit_h = (p["pit_mm"] / tot_h) * vh
    oh_h = (p["oh_mm"] / tot_h) * vh
    trv_h = vh - pit_h - oh_h

    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.rect(vx, vy, vw, pit_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#fef3c7"))
    c.rect(vx, vy + pit_h + trv_h, vw, oh_h, fill=1, stroke=1)

    c.setFillColor(colors.HexColor("#bae6fd"))
    c.rect(vx + 35, vy + pit_h + 10, 75, 70, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 7)
    c.drawCentredString(vx + 72.5, vy + pit_h + 42, "CABIN")

    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.rect(vx + 130, vy + pit_h + trv_h - 65, 22, 60, fill=1, stroke=1)

    _dim_v(c, vy, vy + pit_h, vx - 14, f"PIT {p['pit_mm']}", "#dc2626", True)
    _dim_v(c, vy + pit_h, vy + pit_h + trv_h, vx - 14, f"TRAVEL {p['travel_mm']}", "#0284c7", True)
    _dim_v(c, vy + pit_h + trv_h, vy + vh, vx - 14, f"OH {p['oh_mm']}", "#1e3a8a", True)
    _dim_v(c, vy, vy + vh, vx + vw + 14, f"TOTAL {p['total_h']} MM", "#0f172a", False)

    rx, ry = 250, ph - 90
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bld, 10.5)
    c.drawRightString(pw - 32, ry, ar("كميات السكك والحبال والكونسولات"))
    ry -= 18
    bom_items = [
        ("طول عمود السكة الكلي", f"{p['rail_total_len']} mm ({p['rail_bars_5m']} عود 5 متر لكل خط)"),
        ("عدد مستويات الكونسولات", f"{p['bkt_levels']} مستوى (تباعد <= 2000 mm)"),
        ("حبال الجر الفولاذية", f"{p['ropes_count']} حبال قطر {p['rope_dia']} (إجمالي {p['total_rope_m']} متر)"),
        ("الكابل المرن (Travelling)", f"{p['trav_cable_m']} متر"),
    ]
    for lbl, val in bom_items:
        c.setFillColor(colors.HexColor("#f8fafc"))
        c.rect(rx, ry - 20, pw - rx - 32, 20, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bld, 8.2)
        c.drawRightString(pw - 38, ry - 14, ar(lbl))
        c.setFont(f_reg, 8.2)
        c.drawString(rx + 6, ry - 14, ar(val))
        ry -= 20

    ty_cut = 285
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bld, 11)
    c.drawRightString(pw - 32, ty_cut, ar("جدول تقطيع ألواح الكابينة للمصنع (Factory Sheet Metal Cut-List)"))
    ty_cut -= 18
    for item in p["cut_list"]:
        if item["qty"] <= 0:
            continue
        c.setFillColor(colors.HexColor("#f1f5f9"))
        c.rect(32, ty_cut - 20, pw - 64, 20, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bld, 8.5)
        c.drawRightString(pw - 38, ty_cut - 14, ar(item["part"]))
        c.drawCentredString(pw / 2.0 - 20, ty_cut - 14, f"QTY: {item['qty']}")
        c.drawString(40, ty_cut - 14, item["dim"])
        ty_cut -= 20

    c.showPage()
    c.save()
    return buf.getvalue()
    
