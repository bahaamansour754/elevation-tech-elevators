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
from cad_drawer import render_euf_cad_page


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
    p_cad = {
        "scheme": f"{'STEEL' if is_st else 'CONC'} {sw_mm}.{sd_mm}.{cw_mm}.{cd_mm}",
        "client_en": str(d.get("client", "VIP CLIENT"))[:26],
        "loc_en": str(d.get("location", "RIYADH - KSA"))[:24],
        "mat_en": "STEEL STRUCTURE" if is_st else "REINFORCED CONCRETE",
        "door_en": dlbl.upper(),
        "car_rail_dim": "16-75-90 mm" if "90" in str(d["car_rail"]) else ("16-89-114 mm" if "114" in str(d["car_rail"]) else "9-62-75 mm"),
        "cwt_rail_dim": "9-62-75 mm" if "75" in str(d["cwt_rail"]) else "16-75-90 mm",
        "ref": f"{ref}-02",
        "sw_mm": sw_mm, "sd_mm": sd_mm, "cw_mm": cw_mm, "cd_mm": cd_mm,
        "dop_mm": dop_mm, "rough_w": rough_w, "car_cx": car_cx,
        "rl_mm": rl_mm, "rr_mm": rr_mm, "car_dbg": car_dbg,
        "bkt_l": bkt_l, "bkt_r": bkt_r, "jamb_l": jamb_l, "jamb_r": jamb_r,
        "fgap": fgap, "rgap": rgap, "wtk": wtk,
        "cwt_dbg": cwt_dbg, "cwt_top": cwt_top, "cwt_bot": cwt_bot, "gap_cwt": gap_cwt,
        "is_st": is_st, "is_rr": is_rr, "is_rt": is_rt,
        "is_tl": is_tl, "is_sm": is_sm, "is_180": is_180,
        "oh_mm": oh_mm, "pit_mm": pit_mm, "stops": stops,
    }
    render_euf_cad_page(c, lw, lh, d, p_cad)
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
    
