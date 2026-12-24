import io
import os
import math
from datetime import datetime
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table, TableStyle


def ar(t):
    return get_display(arabic_reshaper.reshape(str(t))) if t else ""


def get_fonts():
    r = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
    b = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
    if os.path.exists(r):
        pdfmetrics.registerFont(TTFont("ArR", r))
        pdfmetrics.registerFont(TTFont("ArB", b if os.path.exists(b) else r))
        return "ArR", "ArB"
    return "Helvetica", "Helvetica-Bold"


def wm(c, w, h, fb):
    c.saveState()
    c.translate(w / 2.0, h / 2.0)
    c.rotate(32)
    c.setFillColor(colors.HexColor("#eef2f6"))
    c.setFont("Helvetica-Bold", 44)
    c.drawCentredString(0, 12, "ELEVATION TECH")
    c.setFont(fb, 20)
    c.drawCentredString(0, -20, ar("شركة إيليفيشن تك للمصاعد"))
    c.restoreState()


def hf(c, w, h, fr, fb, pg, tot, ttl, dwg):
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(24, h - 66, w - 48, 46, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.rect(24, h - 69, w - 48, 3, fill=1, stroke=0)
    lg = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if lg:
        c.setFillColor(colors.white)
        c.roundRect(w - 78, h - 61, 46, 36, 4, fill=1, stroke=0)
        c.drawImage(lg, w - 75, h - 58, width=40, height=30, preserveAspectRatio=True, mask="auto")
    rx = w - 88 if lg else w - 34
    c.setFillColor(colors.white)
    c.setFont(fb, 11.5)
    c.drawRightString(rx, h - 37, ar("شركة إيليفيشن تك لهندسة وتركيبات المصاعد"))
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.setFont(fr, 8.5)
    c.drawRightString(rx, h - 52, ar(ttl))
    c.setFillColor(colors.HexColor("#e0f2fe"))
    c.setFont("Helvetica-Bold", 7.8)
    c.drawString(34, h - 37, f"DWG NO: {dwg} | REV: 00")
    c.setFont("Helvetica", 7.4)
    c.drawString(34, h - 52, f"ISO 8100-1 / EN 81-20 / SBC 1101 • {datetime.now().strftime('%Y-%m-%d')}")
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(0.8)
    c.line(24, 28, w - 24, 28)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont(fr, 7.4)
    c.drawRightString(w - 24, 16, ar("شركة إيليفيشن تك للمصاعد • الرياض، المملكة العربية السعودية"))
    c.setFont("Helvetica-Bold", 7.4)
    c.drawString(24, 16, f"Page {pg} of {tot} | All Dimensions in mm")
    
def dh(c, x1, x2, y, txt, col="#0f172a", abv=True, fs=5.2, ey=None):
    if abs(x2 - x1) < 2:
        return
    c.saveState()
    if ey is not None:
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.3)
        c.line(x1, ey, x1, y + (2 if abv else -2))
        c.line(x2, ey, x2, y + (2 if abv else -2))
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.55)
    c.line(x1, y, x2, y)
    c.line(x1, y - 2.5, x1, y + 2.5)
    c.line(x2, y - 2.5, x2, y + 2.5)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString((x1 + x2) / 2.0, y + (2.5 if abv else -6.8), str(txt))
    c.restoreState()


def dv(c, y1, y2, x, txt, col="#0f172a", lft=True, fs=5.2, ex=None):
    if abs(y2 - y1) < 2:
        return
    c.saveState()
    if ex is not None:
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.3)
        c.line(ex, y1, x + (-2 if lft else 2), y1)
        c.line(ex, y2, x + (-2 if lft else 2), y2)
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.55)
    c.line(x, y1, x, y2)
    c.line(x - 2.5, y1, x + 2.5, y1)
    c.line(x - 2.5, y2, x + 2.5, y2)
    c.translate(x + (-3.5 if lft else 6.8), (y1 + y2) / 2.0)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString(0, 0, str(txt))
    c.restoreState()


def sigs(c, w, yb, fr, fb, cl):
    c.saveState()
    c.setStrokeColor(colors.HexColor("#94a3b8"))
    c.setLineWidth(0.7)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(fb, 8.8)
    c.drawCentredString(145, yb + 52, ar("اعتماد المالك / المقاول العام"))
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont(fr, 8.0)
    c.drawCentredString(145, yb + 38, ar(f"المشروع / العميل: {cl}"))
    c.line(55, yb + 14, 235, yb + 14)
    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont(fr, 7.5)
    c.drawCentredString(145, yb + 2, ar("التوقيع والختم والتاريخ"))
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(fb, 8.8)
    c.drawCentredString(w - 145, yb + 52, ar("إعداد واعتماد الهندسة والتركيبات"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(fb, 8.2)
    c.drawCentredString(w - 145, yb + 38, ar("م. بهاء منصور — مدير الهندسة والتركيبات"))
    c.line(w - 235, yb + 14, w - 55, yb + 14)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.setFont(fr, 7.5)
    c.drawCentredString(w - 145, yb + 2, ar("شركة إيليفيشن تك • الرياض KSA"))
    c.restoreState()


def build_shop_drawing_pdf(d):
    buf = io.BytesIO()
    fr, fb = get_fonts()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    ref = f"ET-SD-{datetime.now().strftime('%y%m%d')}"
    sw_mm, sd_mm = int(d["sw"] * 10), int(d["sd"] * 10)
    pit_mm, oh_mm = int(d["pit_cm"] * 10), int(d["oh_cm"] * 10)
    stops = int(d["stops"])
    travel_mm = int(d.get("travel_m", (stops - 1) * 3.2) * 1000)
    tot_h = pit_mm + travel_mm + oh_mm

    is_st = "Steel" in d["shaft_mat"] or "حديد" in d["shaft_mat"]
    is_tl = "تلسكوبي" in d["dtype"] or "Telescopic" in d["dtype"]
    is_sm = "نصف" in d["dtype"] or "Semi" in d["dtype"]
    is_180 = "180" in d["doors_cfg"] or "مقابل" in d["doors_cfg"]
    is_rr, is_rt = "خلف" in d["cw"], "يمين" in d["cw"]

    wtk = int(d.get("wall_thick", 35))
    shg = int(d.get("shoe_gap", 10))
    sld = int(d.get("sill_depth", 20 if is_sm else 35))
    rng = int(d.get("run_gap", 30))
    cdd = int(d.get("car_door_depth", 90 if is_sm else 110))
    rmg = int(d.get("rough_margin", 160))
    cwt_z = int(d.get("cwt_zone", 220))
    rail_h = 75 if "90" in str(d["car_rail"]) else (89 if "114" in str(d["car_rail"]) else 62)

    avail_w = sw_mm - (0 if is_rr else cwt_z)
    cw_mm = min(int(d["cab_w"] * 10), avail_w - 2 * (wtk + shg + rail_h + 55))
    dop_mm = min(int(d["door_op"] * 10), cw_mm)
    fgap = sld + rng + cdd
    rgap_min = int(d.get("rear_gap", 240 if is_rr else 75))
    cd_mm = (sd_mm - 2 * fgap) if is_180 else min(int(d["cab_d"] * 10), sd_mm - fgap - rgap_min - 2 * wtk)
    rgap = fgap if is_180 else (sd_mm - fgap - cd_mm)

    half_span = cw_mm / 2.0 + wtk + shg
    car_cx = (sw_mm / 2.0) if is_rr else ((avail_w / 2.0) if is_rt else (cwt_z + avail_w / 2.0))
    rl_mm, rr_mm = car_cx - half_span, car_cx + half_span
    car_dbg = int(round(rr_mm - rl_mm))
    bkt_l = int(round(rl_mm - rail_h))
    bkt_r = int(round(sw_mm - rr_mm - rail_h))
    jamb_l = int(round(car_cx - dop_mm / 2.0))
    jamb_r = sw_mm - dop_mm - jamb_l
    rough_w = dop_mm + rmg
    cwt_dbg = min(int(cd_mm * 0.68), sd_mm - 320)
    cwt_top = int((sd_mm - cwt_dbg) / 2)
    cwt_bot = sd_mm - cwt_top - cwt_dbg
    gap_cwt = int(round((car_cx - cw_mm / 2 - wtk - 145) if not (is_rr or is_rt) else ((sw_mm - (car_cx + cw_mm / 2 + wtk) - 145) if is_rt else (rgap - 145))))
    wm(c, w, h, fb)
    hf(c, w, h, fr, fb, 1, 3, "تقرير المواصفات الفنية واشتراطات تنفيذ البئر", f"{ref}-01")
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.roundRect(24, h - 126, w - 48, 46, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(fb, 10.0)
    c.drawRightString(w - 34, h - 95, ar(f"العميل / المشروع: {d['client']}"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(fr, 8.5)
    c.drawRightString(w - 34, h - 112, ar(f"الموقع: {d['location']}"))
    c.drawString(34, h - 95, ar(f"هيكل البئر: {d['shaft_mat']}"))
    c.setFont("Helvetica-Bold", 8.2)
    c.drawString(34, h - 112, f"Total Shaft Height: {tot_h} mm ({stops} Stops)")

    kw = round((d["load"] * float(str(d["speed"]).split()[0]) * 9.81) / 1600, 1)
    dlbl = "Semi-Auto Swing" if is_sm else ("2-Panel Telescopic" if is_tl else "2-Panel Center")
    rows = [
        [ar("ملاحظات فنية للموقع والمصنع"), ar("القيمة المعتمدة"), ar("البند الهندسي"), ar("م")],
        [ar("أبعاد صافية داخل البئر"), f"{sw_mm} x {sd_mm} mm", ar("مقاس البئر الداخلي"), "1"],
        [ar("أبعاد صافية داخل الكابينة"), f"{cw_mm} x {cd_mm} x 2200 mm", ar("مقاس الكابينة الداخلي"), "2"],
        [ar("للتصنيع بالورشة (شامل العزل)"), f"{cw_mm + 2 * wtk} x {cd_mm + 2 * wtk} mm", ar("المقاس الخارجي للكابينة"), "3"],
        [ar("تشغيل هادئ وتوقف ناعم"), f"{d['load']} kg ({d['prs']}P) | {d['speed']}", ar("الحمولة المقننة والسرعة"), "4"],
        [ar("تشطيب ستانلس ستيل"), f"{dop_mm} x 2050 mm | {dlbl}", ar("مقاس ونوع باب المصعد"), "5"],
        [ar("تُجهّز من مقاول البناء"), f"{rough_w} x 2200 mm", ar("الفتحة الإنشائية الخام للباب"), "6"],
        [ar("صافي أسفل البلاط وأعلى وقفة"), f"Pit: {pit_mm} mm | OH: {oh_mm} mm", ar("عمق الحفرة والارتفاع العلوي"), "7"],
        [ar("مسافة تباعد السكك والكونسولات"), f"DBG: {car_dbg}mm | BKT L:{bkt_l} R:{bkt_r}", ar("سكك وكونسولات الكابينة"), "8"],
        [ar("ماكينة جيرلس موفرة للطاقة"), f"~{kw} kW | 3Ph-380V-60Hz | 2:1", ar("قدرة الماكينة ونظام الجر"), "9"],
        [ar("أحمال التصميم على أرضية الحفرة"), f"R1 = {d['r1_kn']} kN | R2 = {d['r2_kn']} kN", ar("ردود الأفعال الإنشائية"), "10"],
    ]
    tbl = Table(rows, colWidths=(170, 175, 173, 28), rowHeights=24)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), fb),
        ("FONTNAME", (0, 1), (0, -1), fr),
        ("FONTNAME", (1, 1), (1, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 1), (2, -1), fb),
        ("FONTNAME", (3, 1), (3, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.0),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    tbl.wrapOn(c, w, h)
    tbl.drawOn(c, 24, h - 418)

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.roundRect(24, 150, w - 48, 122, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(fb, 9.2)
    c.drawRightString(w - 34, 255, ar("اشتراطات التنفيذ للمقاول قبل توريد وتركيب المصعد:"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(fr, 7.6)
    notes = [
        f"1. تجهيز الفتحة الإنشائية للأبواب بمقاس ({rough_w} مم عرض × 2200 مم ارتفاع من منسوب البلاط) لتفادي التكسير.",
        "2. الالتزام بشاقولية واستقامة جدران البئر بحد أقصى انحراف ±15 مم لكامل الارتفاع وعزل الحفرة مائياً.",
        "3. خلو بئر المصعد تماماً من أي مواسير مياه أو صرف صحي أو تمديدات كهربائية لا تخص المصعد.",
        "4. توفير قاطع كهربائي رئيسي 3 فاز (380 فولت / 60 هرتز) أعلى البئر مع خط تأريض مستقل ومعتمد.",
        f"5. توفير فتحة تهوية أعلى البئر بمساحة لا تقل عن {int(round((sw_mm * sd_mm * 0.01) / 100.0))} سم² وخطاف تعليق بالسقف يتحمل 2000 كجم.",
    ]
    for i, n in enumerate(notes):
        c.drawRightString(w - 34, 237 - i * 17.5, ar(n))
    sigs(c, w, 52, fr, fb, d["client"])
    c.showPage()
    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    wm(c, lw, lh, fb)
    hf(c, lw, lh, fr, fb, 2, 3, "المسقط الأفقي التنفيذي والتصنيعي للبئر (Workshop Plan)", f"{ref}-02")
    bx, by, bw, bh = 24, 38, lw - 48, lh - 112
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.2)
    c.rect(bx, by, bw, bh)
    sw_l, tw_r = 175, 195
    sx_l, tx_r = bx, bx + bw - tw_r
    cx0, cw_cad = sx_l + sw_l, tx_r - (sx_l + sw_l)

    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(sx_l, by + bh - 22, sw_l, 22, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.6)
    c.drawCentredString(sx_l + sw_l / 2.0, by + bh - 14, "FACTORY & SITE CUT-LIST (mm)")
    ty = by + bh - 22
    specs = [
        ("1. Shaft Clear (W x D)", f"{sw_mm} x {sd_mm} mm"),
        ("2. Car Clear (Inner)", f"{cw_mm} x {cd_mm} x 2200 mm"),
        ("3. Car Box (Factory Outer)", f"{cw_mm + 2 * wtk} x {cd_mm + 2 * wtk} mm"),
        ("4. Car Sling Frame", f"{car_dbg - 60} mm (DBG - 60)"),
        ("5. Door Clear Opening", f"{dop_mm} x 2050 mm"),
        ("6. Civil Rough Opening", f"{rough_w} x 2200 mm"),
        ("7. Wall Jambs (L / R)", f"L: {jamb_l} mm | R: {jamb_r} mm"),
        ("8. Front Clearance", f"{sld}+{rng}+{cdd} = {fgap} mm"),
        ("9. Car Guide Rail DBG", f"{car_dbg} mm ({d['car_rail']})"),
        ("10. Car Brackets (L / R)", f"L: {bkt_l} mm | R: {bkt_r} mm"),
        ("11. CWT DBG / Frame", f"DBG {cwt_dbg} | Frame {cwt_dbg - 40}"),
        ("12. Car-CWT Safety Gap", f"{max(50, gap_cwt)} mm (Min 50)"),
    ]
    for idx, (k, v) in enumerate(specs):
        rh = 24.5
        if idx % 2 == 1:
            c.setFillColor(colors.HexColor("#f8fafc"))
            c.rect(sx_l, ty - rh, sw_l, rh, fill=1, stroke=0)
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.line(sx_l, ty - rh, sx_l + sw_l, ty - rh)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 5.5)
        c.drawString(sx_l + 5, ty - 8.5, k)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 6.8)
        c.drawString(sx_l + 5, ty - 18.5, v)
        ty -= rh

    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.rect(tx_r, by, tw_r, bh, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(tx_r, by + bh - 26, tw_r, 26, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(tx_r + tw_r / 2.0, by + bh - 10, "ELEVATION TECH • KSA")
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.drawCentredString(tx_r + tw_r / 2.0, by + bh - 20, f"{'STEEL' if is_st else 'CONC'} {sw_mm}.{sd_mm}.{cw_mm}.{cd_mm}")

    def tbr(yt, hr, l1, v1, l2=None, v2=None):
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.line(tx_r, yt - hr, tx_r + tw_r, yt - hr)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 5.4)
        c.drawString(tx_r + 5, yt - 8, l1)
        ha1 = any("\u0600" <= ch <= "\u06FF" for ch in str(v1))
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(fb if ha1 else "Helvetica-Bold", 6.6)
        c.drawString(tx_r + 5, yt - 17, ar(str(v1)) if ha1 else str(v1))
        if l2:
            m = tx_r + tw_r / 2.0
            c.line(m, yt, m, yt - hr)
            c.setFillColor(colors.HexColor("#475569"))
            c.setFont("Helvetica-Bold", 5.4)
            c.drawString(m + 5, yt - 8, l2)
            ha2 = any("\u0600" <= ch <= "\u06FF" for ch in str(v2))
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont(fb if ha2 else "Helvetica-Bold", 6.6)
            c.drawString(m + 5, yt - 17, ar(str(v2)) if ha2 else str(v2))

    yc = by + bh - 26
    tbr(yc, 21, "PROJECT / CLIENT", d["client"][:25])
    yc -= 21
    tbr(yc, 21, "LOCATION", d["location"][:25])
    yc -= 21
    tbr(yc, 21, "DATE", datetime.now().strftime("%d/%m/%Y"), "SCALE", "1 : 20")
    yc -= 21
    tbr(yc, 21, "CAPACITY", f"{d['load']} KG ({d['prs']}P)", "SPEED / STOPS", f"{d['speed']} | {stops}F")
    yc -= 21
    tbr(yc, 21, "DRIVE / ROPING", f"{str(d['m_type']).split()[0]} | 2:1", "DOOR", dlbl[:14])
    yc -= 21
    tbr(yc, 21, "OH / PIT (mm)", f"{oh_mm} / {pit_mm}", "DWG NO", f"{ref}-02")
    yc -= 21
    c.setFillColor(colors.HexColor("#f0f9ff"))
    c.rect(tx_r, yc - 52, tw_r, 52, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 6.0)
    c.drawString(tx_r + 5, yc - 10, "CLIENT / SITE APPROVAL:")
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica", 5.6)
    c.drawString(tx_r + 5, yc - 22, "[  ] APPROVED FOR FABRICATION")
    c.drawString(tx_r + 5, yc - 34, "Name: _________")
    c.drawString(tx_r + 5, yc - 46, "Sign / Date: _______")
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 6.5)
    c.drawCentredString(tx_r + tw_r / 2.0, by + 6, "Eng. Bahaa Mansour • Elevation Tech")
    sc = min((cw_cad - 110.0) / max(1, sw_mm), (bh - 108.0) / max(1, sd_mm))
    W, D = sw_mm * sc, sd_mm * sc
    ox, oy = cx0 + (cw_cad - W) / 2.0 + 4.0, by + (bh - D) / 2.0
    wt = 11 if is_st else 14

    if is_st:
        c.setFillColor(colors.HexColor("#e0f2fe"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.rect(ox - 5, oy - 5, W + 10, D + 10, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        for scx in [ox - 11, ox + W]:
            for scy in [oy - 11, oy + D]:
                c.rect(scx, scy, 11, 11, fill=1, stroke=1)
                c.line(scx, scy, scx + 11, scy + 11)
    else:
        c.setFillColor(colors.HexColor("#f8fafc"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1.2)
        c.rect(ox - wt, oy - wt, W + wt * 2, D + wt * 2, fill=1, stroke=1)
        c.saveState()
        c.setStrokeColor(colors.HexColor("#2563eb"))
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setLineWidth(0.45)
        for gx in range(int(ox - wt + 4), int(ox + W + wt - 4), 14):
            for gy in [oy - wt + 4, oy + D + 4]:
                c.line(gx, gy, gx + 4, gy + 5)
                c.line(gx + 4, gy + 5, gx + 6, gy + 1)
                c.line(gx + 6, gy + 1, gx, gy)
                c.circle(gx + 9, gy + 4, 0.5, fill=1, stroke=0)
        for gy in range(int(oy - wt + 4), int(oy + D + wt - 4), 14):
            for gx in [ox - wt + 4, ox + W + 4]:
                c.line(gx, gy, gx + 5, gy + 4)
                c.line(gx + 5, gy + 4, gx + 1, gy + 6)
                c.line(gx + 1, gy + 6, gx, gy)
                c.circle(gx + 4, gy + 9, 0.5, fill=1, stroke=0)
        c.restoreState()
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)

    cx, cy = ox + (car_cx - cw_mm / 2.0) * sc, oy + fgap * sc
    cwp, cdp, dopp = cw_mm * sc, cd_mm * sc, dop_mm * sc
    clx, ry = ox + car_cx * sc, cy + cdp / 2.0

    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.rect(cx - 5, ry - 4.5, cwp + 10, 9, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setLineWidth(1.2)
    c.rect(cx, cy, cwp, cdp, fill=1, stroke=1)
    c.setLineWidth(0.6)
    c.rect(cx + 3.2, cy + 3.2, cwp - 6.4, cdp - 6.4, fill=0, stroke=1)

    c.saveState()
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(0.45)
    c.setDash(5, 3)
    c.line(clx, oy - wt - 4, clx, oy + D + wt + 4)
    c.line(ox - wt - 4, ry, ox + W + wt + 4, ry)
    c.restoreState()

    dh(c, cx + 3.2, cx + cwp - 3.2, cy + cdp * 0.72, f"CW {cw_mm}", "#dc2626", abv=True)
    dv(c, cy + 3.2, cy + cdp - 3.2, cx + cwp * 0.76, f"CD {cd_mm}", "#dc2626", lft=False)

    rlx, rrx = ox + rl_mm * sc, ox + rr_mm * sc
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.rect(ox, ry - 3, max(3, rlx - ox - 2.5), 6, fill=1, stroke=1)
    c.rect(rrx + 2.5, ry - 3, max(3, (ox + W) - (rrx + 2.5)), 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(ox, ry - 6, 2.2, 12, fill=1, stroke=0)
    c.rect(ox + W - 2.2, ry - 6, 2.2, 12, fill=1, stroke=0)
    c.rect(rlx - 2.2, ry - 4.5, 2.2, 9, fill=1, stroke=0)
    c.rect(rlx, ry - 1.2, 5.5, 2.4, fill=1, stroke=0)
    c.rect(rrx, ry - 4.5, 2.2, 9, fill=1, stroke=0)
    c.rect(rrx - 5.5, ry - 1.2, 5.5, 2.4, fill=1, stroke=0)
    c.rect(rlx + 1.5, ry - 3.5, 5.5, 7, fill=0, stroke=1)
    c.rect(rrx - 7.0, ry - 3.5, 5.5, 7, fill=0, stroke=1)
    if not is_rr:
        cwtw = 120 * sc
        cwtx = (ox + W - cwtw - 7) if is_rt else (ox + 7)
        cwtcx = cwtx + cwtw / 2.0
        cwth = cwt_dbg * sc
        cy1, cy2 = ry - cwth / 2.0, ry + cwth / 2.0
        shh = 65 * sc
        c.setFillColor(colors.white)
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1.0)
        c.rect(cwtx, cy1, cwtw, cwth, fill=1, stroke=1)
        c.setLineWidth(0.6)
        c.rect(cwtx + 2, cy1 + shh, cwtw - 4, cwth - 2 * shh, fill=0, stroke=1)
        c.line(cwtcx - 1.3, cy1 + shh, cwtcx - 1.3, cy2 - shh)
        c.line(cwtcx + 1.3, cy1 + shh, cwtcx + 1.3, cy2 - shh)
        wx = (ox + W) if is_rt else ox
        for syr, dy in [(cy1, -1), (cy2, 1)]:
            c.setFillColor(colors.HexColor("#0f172a"))
            c.rect(cwtcx - 4, syr if dy > 0 else syr - 2, 8, 2, fill=1, stroke=0)
            c.rect(cwtcx - 1.2, syr - 4 if dy > 0 else syr, 2.4, 4, fill=1, stroke=0)
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(min(wx, cwtcx - 4), syr + (2 if dy > 0 else -5), abs(wx - cwtcx) + 4, 3, fill=1, stroke=1)
        c.saveState()
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(0.65)
        for ro in range(0, 14, 3):
            c.line(cwtcx - 3, ry - 7 + ro, rlx + 7, ry - 7 + ro)
        c.restoreState()
        dv(c, cy2, oy + D, ox - wt - 9, f"{cwt_top}", "#0f172a", lft=True, ex=ox)
        dv(c, cy2 - shh, cy2, ox - wt - 9, "65", "#0f172a", lft=True)
        dv(c, cy1 + shh, cy2 - shh, ox - wt - 9, f"CW DBG {cwt_dbg - 130}", "#1e3a8a", lft=True)
        dv(c, cy1, cy1 + shh, ox - wt - 9, "65", "#0f172a", lft=True)
        dv(c, oy, cy1, ox - wt - 9, f"{cwt_bot}", "#0f172a", lft=True, ex=ox)
        dv(c, oy, oy + D, ox - wt - 21, f"GAP {max(50, gap_cwt)} mm", "#dc2626", lft=True)
    else:
        c.setFillColor(colors.white)
        c.rect(clx - cwp * 0.3, oy + D - 16, cwp * 0.6, 9, fill=1, stroke=1)

    def dr_door(dy, top=False):
        dx = clx - dopp / 2.0
        yw = dy if top else dy - wt
        c.setFillColor(colors.white)
        c.rect(dx, yw, dopp, wt, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#334155"))
        c.rect(dx - 4, yw, 4, wt, fill=1, stroke=1)
        c.rect(dx + dopp, yw, 4, wt, fill=1, stroke=1)
        yld = (dy + 1) if top else (dy - 6)
        c.setFillColor(colors.HexColor("#f59e0b" if is_sm else "#10b981"))
        c.rect(dx, yld, dopp, 4.5, fill=1, stroke=1)
        ycd = (cy + cdp + 1) if top else (cy - 6)
        pl = (dopp * 0.1) if is_tl else (dopp * 0.28)
        pr = (dopp * 0.45) if is_tl else (dopp * 0.28)
        c.setFillColor(colors.HexColor("#0284c7"))
        c.rect(dx - pl, ycd, dopp + pl + pr, 4.5, fill=1, stroke=1)

    dr_door(oy, False)
    if is_180:
        dr_door(oy + D, True)

    sxd = clx - dopp / 2.0
    rop = rough_w * sc
    dh(c, ox, rlx, oy + D + wt + 9, f"BKT {bkt_l}", "#1e3a8a", abv=True, ey=oy + D)
    dh(c, rlx, rrx, oy + D + wt + 9, f"CAR DBG {car_dbg}", "#1e3a8a", abv=True, ey=oy + D)
    dh(c, rrx, ox + W, oy + D + wt + 9, f"BKT {bkt_r}", "#1e3a8a", abv=True, ey=oy + D)
    dh(c, cx - 2, cx + cwp + 2, oy + D + wt + 21, f"CAR OUTER {cw_mm + 2 * wtk} mm", "#475569", abv=True, ey=cy + cdp)
    dh(c, ox, clx, oy + D + wt + 33, f"CAR CL {int(round(car_cx))} mm", "#0284c7", abv=True, ey=oy + D)
    dh(c, ox, sxd, oy - wt - 9, f"{jamb_l}", "#0f172a", abv=False, ey=oy - wt)
    dh(c, sxd, sxd + dopp, oy - wt - 9, f"OP {dop_mm}", "#059669", abv=False)
    dh(c, sxd + dopp, ox + W, oy - wt - 9, f"{jamb_r}", "#0f172a", abv=False, ey=oy - wt)
    dh(c, clx - rop / 2.0, clx + rop / 2.0, oy - wt - 21, f"ROUGH OP {rough_w} mm", "#dc2626", abv=False)
    dh(c, ox, ox + W, oy - wt - 33, f"SHAFT WIDTH {sw_mm} mm", "#0284c7", abv=False, ey=oy - wt)
    dv(c, oy, cy, ox + W + wt + 9, f"{fgap}", "#475569", lft=False, ex=ox + W)
    dv(c, cy, cy + cdp, ox + W + wt + 9, f"OUTER D {cd_mm + 2 * wtk}", "#0f172a", lft=False, ex=cx + cwp)
    dv(c, cy + cdp, oy + D, ox + W + wt + 9, f"{rgap}", "#475569", lft=False, ex=ox + W)
    dv(c, oy, oy + D, ox + W + wt + 21, f"SHAFT DEPTH {sd_mm} mm", "#0284c7", lft=False, ex=ox + W)
    c.showPage()
    c.setPageSize(A4)
    wm(c, w, h, fb)
    hf(c, w, h, fr, fb, 3, 3, "المقطع الرأسي وجدول تقطيع السكك والكونسولات", f"{ref}-03")
    sx, sw3 = 165, 180
    ypb, pith = 272, 48
    yflg = ypb + pith
    flh = min(66, int(280 / max(1, stops - 1)))
    yflt = yflg + (stops - 1) * flh
    ytop = yflt + 76
    c.setFillColor(colors.HexColor("#f0f9ff" if is_st else "#e2e8f0"))
    c.setStrokeColor(colors.HexColor("#0284c7" if is_st else "#0f172a"))
    c.rect(sx - 10, ypb - 10, sw3 + 20, ytop - ypb + 20, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.rect(sx, ypb, sw3, ytop - ypb, fill=1, stroke=1)
    cwtsx, carsx = sx + 24, sx + sw3 / 2.0 + 12
    c.setStrokeColor(colors.HexColor("#475569"))
    c.setLineWidth(1.2)
    c.line(cwtsx, ypb + 1, cwtsx, ytop - 22)
    c.line(carsx, ypb + 1, carsx, ytop - 22)
    for byp in range(int(ypb + 14), int(ytop - 24), 32):
        c.setFillColor(colors.HexColor("#64748b"))
        c.rect(sx, byp, 24, 3, fill=1, stroke=0)
        c.rect(carsx, byp, sx + sw3 - carsx, 3, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.roundRect(sx + 12, ytop - 22, sw3 - 24, 17, 3, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.2)
    c.drawCentredString(sx + sw3 / 2.0, ytop - 16, "GEARLESS MACHINE & SHEAVE")
    c.setStrokeColor(colors.HexColor("#dc2626"))
    c.setLineWidth(0.9)
    c.line(cwtsx, ytop - 22, cwtsx, ypb + 85)
    c.line(carsx, ytop - 22, carsx, yflt + 50)
    c.setFillColor(colors.HexColor("#64748b"))
    c.rect(cwtsx - 6, ypb + 35, 12, 50, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#f59e0b"))
    c.rect(carsx - 6, ypb + 1, 12, 14, fill=1, stroke=1)
    c.rect(cwtsx - 5, ypb + 1, 10, 12, fill=1, stroke=1)

    fn = ["الدور الأرضي", "الدور الأول", "الدور الثاني", "الدور الثالث", "الدور الرابع", "الدور الخامس"]
    for i in range(stops):
        fy = yflg + i * flh
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.rect(sx + sw3 + 10, fy - 5, 75, 6, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#bae6fd"))
        c.rect(sx + sw3 - 3, fy + 1, 8, 38, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(fb, 7.5)
        c.drawCentredString(sx + sw3 + 47, fy + 8, ar(fn[i] if i < len(fn) else f"F{i}"))
        if is_180:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(sx - 85, fy - 5, 75, 6, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#bbf7d0"))
            c.rect(sx - 5, fy + 1, 8, 38, fill=1, stroke=1)

    cw3, ch3 = 78, 46
    cx3, cy3 = carsx - cw3 / 2.0, yflt + 3
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.rect(cx3, cy3, cw3, ch3, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(cx3 + cw3 / 2.0, cy3 + 25, f"{d['load']} KG ({d['prs']}P)")
    c.setFont("Helvetica", 6.0)
    c.drawCentredString(cx3 + cw3 / 2.0, cy3 + 13, "CH 2200 | OPH 2050")
    dx1 = sx - 94 if is_180 else sx - 20
    dv(c, ypb, yflg, dx1, f"PIT {pit_mm}", "#dc2626", lft=True, ex=sx)
    dv(c, yflg, yflt, dx1, f"TRAVEL {travel_mm}", "#0f172a", lft=True, ex=sx)
    dv(c, yflt, ytop, dx1, f"OH {oh_mm}", "#0284c7", lft=True, ex=sx)
    dv(c, ypb, ytop, dx1 - 14, f"TOTAL H {tot_h} mm", "#1e3a8a", lft=True, ex=sx)

    rrun = tot_h - 120
    b5, rem = rrun // 5000, rrun % 5000
    bktn = math.ceil(rrun / 2000) + 1
    bt = Table([
        [ar("الكمية والمقاس للمصنع والموقع"), ar("بند التوريد والتركيب (BOM)")],
        [f"2 Lines x ({b5}x 5000mm + 1x {rem}mm) - {d['car_rail']}", ar("سكك توجيه الكابينة (Car Rails)")],
        [f"2 Lines x ({b5}x 5000mm + 1x {rem}mm) - {d['cwt_rail']}", ar("سكك توجيه الثقل (CWT Rails)")],
        [f"Car: {bktn * 2} pcs | CWT: {bktn * 2} pcs (Max Pitch 2000mm)", ar("كونسولات التثبيت (1st @ 300mm)")],
        [f"Ropes: ~{int((tot_h * 2.3) / 1000)}m/line | Flex Cable: ~{int((tot_h * 0.65) / 1000)}m", ar("أطوال الحبال والكابل المرن")],
    ], colWidths=(316, 230), rowHeights=21)
    bt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), fb),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 1), (1, -1), fr),
        ("FONTSIZE", (0, 0), (-1, -1), 8.0),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#94a3b8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    bt.wrapOn(c, w, h)
    bt.drawOn(c, 24, 142)
    sigs(c, w, 52, fr, fb, d["client"])
    c.showPage()
    c.save()
    buf.seek(0)
    return buf
    
