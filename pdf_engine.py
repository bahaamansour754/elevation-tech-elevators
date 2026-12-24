import io, os, math
from datetime import datetime
import arabic_reshaper
from bidi.algorithm import get_display
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.pdfgen import canvas
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Table, TableStyle

def ar(text):
    return get_display(arabic_reshaper.reshape(str(text))) if text else ""

def register_arabic_font():
    pairs = [
        ("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"),
        ("/usr/share/fonts/truetype/amiri/Amiri-Regular.ttf", "/usr/share/fonts/truetype/amiri/Amiri-Bold.ttf"),
    ]
    for reg, bold in pairs:
        if os.path.exists(reg):
            pdfmetrics.registerFont(TTFont("ArFont", reg))
            pdfmetrics.registerFont(TTFont("ArFontBold", bold if os.path.exists(bold) else reg))
            return "ArFont", "ArFontBold"
    for root, _, files in os.walk("/usr/share/fonts"):
        for f in files:
            fl = f.lower()
            if ("dejavusans" in fl or "amiri" in fl) and fl.endswith(".ttf") and "[" not in fl and "mono" not in fl:
                full = os.path.join(root, f)
                pdfmetrics.registerFont(TTFont("ArFont", full))
                pdfmetrics.registerFont(TTFont("ArFontBold", full))
                return "ArFont", "ArFontBold"
    return "Helvetica", "Helvetica-Bold"

def draw_watermark(c, w, h, f_bold):
    c.saveState()
    c.translate(w / 2.0, h / 2.0)
    c.rotate(32)
    c.setFillColor(colors.Color(0.06, 0.14, 0.35, alpha=0.055))
    c.setFont("Helvetica-Bold", 48)
    c.drawCentredString(0, 14, "ELEVATION TECH")
    c.setFont(f_bold, 24)
    c.drawCentredString(0, -22, ar("شركة إيليفيشن تك للمصاعد"))
    c.restoreState()

def draw_signatures_clean(c, w, y_top, f_reg, f_bold, client_name):
    c.saveState()
    c.setStrokeColor(colors.HexColor("#cbd5e1"))
    c.setLineWidth(0.8)
    c.line(24, y_top, w - 24, y_top)

    # Right Block: Engineer Signature
    rx = w - 34
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 9.5)
    c.drawRightString(rx, y_top - 16, ar("إعداد واعتماد الهندسة والتركيبات"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 8.8)
    c.drawRightString(rx, y_top - 31, ar("م. بهاء منصور — شركة إيليفيشن تك للمصاعد"))
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.0)
    c.line(rx - 185, y_top - 58, rx, y_top - 58)
    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont(f_reg, 7.6)
    c.drawRightString(rx, y_top - 70, ar("التوقيع والختم الهندسي المعتمد"))

    # Left Block: Client / Contractor Approval
    lx = 34
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 9.5)
    c.drawString(lx, y_top - 16, ar("اعتماد المالك / المقاول للتنفيذ"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 8.8)
    c.drawString(lx, y_top - 31, ar(f"الطرف الأول: {client_name}"))
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.setLineWidth(1.0)
    c.line(lx, y_top - 58, lx + 185, y_top - 58)
    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont(f_reg, 7.6)
    c.drawString(lx, y_top - 70, ar("الاسم والتوقيع والتاريخ"))
    c.restoreState()

def draw_hf(c, w, h, f_reg, f_bold, pg, tot, title_ar, dwg_no):
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(24, h - 66, w - 48, 46, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.rect(24, h - 69, w - 48, 3, fill=1, stroke=0)
    logo = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo:
        c.setFillColor(colors.white)
        c.roundRect(w - 78, h - 61, 46, 36, 4, fill=1, stroke=0)
        c.drawImage(logo, w - 75, h - 58, width=40, height=30, preserveAspectRatio=True, mask="auto")
    rx = w - 88 if logo else w - 34
    c.setFillColor(colors.white)
    c.setFont(f_bold, 11.5)
    c.drawRightString(rx, h - 37, ar("شركة إيليفيشن تك لهندسة وتركيبات المصاعد"))
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.setFont(f_reg, 8.5)
    c.drawRightString(rx, h - 52, ar(title_ar))
    c.setFillColor(colors.HexColor("#e0f2fe"))
    c.setFont("Helvetica-Bold", 7.8)
    c.drawString(34, h - 37, f"DWG NO: {dwg_no} | REV: 00")
    c.setFont("Helvetica", 7.4)
    c.drawString(34, h - 52, f"EN 81-20 / SBC 1101 • {datetime.now().strftime('%Y-%m-%d')}")
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(0.8)
    c.line(24, 28, w - 24, 28)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont(f_reg, 7.4)
    c.drawRightString(w - 24, 16, ar("شركة إيليفيشن تك للمصاعد • الرياض، المملكة العربية السعودية"))
    c.setFont("Helvetica-Bold", 7.4)
    c.drawString(24, 16, f"Page {pg} of {tot} | All Dimensions in mm")

def dim_h(c, x1, x2, y, txt, col="#0f172a", above=True, fs=5.2, ext_y=None):
    if abs(x2 - x1) < 2: return
    c.saveState()
    if ext_y is not None:
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.3)
        c.line(x1, ext_y, x1, y + (2 if above else -2))
        c.line(x2, ext_y, x2, y + (2 if above else -2))
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.55)
    c.line(x1, y, x2, y)
    c.line(x1, y - 2.5, x1, y + 2.5)
    c.line(x2, y - 2.5, x2, y + 2.5)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString((x1 + x2) / 2, y + (2.5 if above else -6.8), str(txt))
    c.restoreState()

def dim_v(c, y1, y2, x, txt, col="#0f172a", left=True, fs=5.2, ext_x=None):
    if abs(y2 - y1) < 2: return
    c.saveState()
    if ext_x is not None:
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.3)
        c.line(ext_x, y1, x + (-2 if left else 2), y1)
        c.line(ext_x, y2, x + (-2 if left else 2), y2)
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.55)
    c.line(x, y1, x, y2)
    c.line(x - 2.5, y1, x + 2.5, y1)
    c.line(x - 2.5, y2, x + 2.5, y2)
    c.translate(x + (-3.5 if left else 6.8), (y1 + y2) / 2)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString(0, 0, str(txt))
    c.restoreState()
    def draw_watermark(c, w, h, f_bold):
    c.saveState()
    c.translate(w / 2.0, h / 2.0)
    c.rotate(32)
    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.setFont("Helvetica-Bold", 46)
    c.drawCentredString(0, 12, "ELEVATION TECH")
    c.setFont(f_bold, 22)
    c.drawCentredString(0, -22, ar("شركة إيليفيشن تك للمصاعد"))
    c.restoreState()

def draw_clean_signatures(c, w, y_base, f_reg, f_bold, client_name):
    c.saveState()
    c.setStrokeColor(colors.HexColor("#94a3b8"))
    c.setLineWidth(0.7)
    # Left: Client / Contractor
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 8.8)
    c.drawCentredString(145, y_base + 52, ar("اعتماد المالك / المقاول العام"))
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont(f_reg, 8.0)
    c.drawCentredString(145, y_base + 38, ar(f"المشروع / العميل: {client_name}"))
    c.line(55, y_base + 14, 235, y_base + 14)
    c.setFillColor(colors.HexColor("#64748b"))
    c.setFont(f_reg, 7.5)
    c.drawCentredString(145, y_base + 2, ar("التوقيع والختم والتاريخ"))

    # Right: Engineering Design Approval
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 8.8)
    c.drawCentredString(w - 145, y_base + 52, ar("إعداد واعتماد الهندسة والتركيبات"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_bold, 8.2)
    c.drawCentredString(w - 145, y_base + 38, ar("م. بهاء منصور — مدير الهندسة والتركيبات"))
    c.line(w - 235, y_base + 14, w - 55, y_base + 14)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.setFont(f_reg, 7.5)
    c.drawCentredString(w - 145, y_base + 2, ar("شركة إيليفيشن تك • الرياض KSA"))
    c.restoreState()

def build_shop_drawing_pdf(d):
    buf = io.BytesIO()
    f_reg, f_bold = register_arabic_font()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    ref = f"ET-SD-{datetime.now().strftime('%y%m%d')}"

    sw_mm = int(round(d["sw"] * 10))
    sd_mm = int(round(d["sd"] * 10))
    pit_mm = int(round(d["pit_cm"] * 10))
    oh_mm = int(round(d["oh_cm"] * 10))
    stops = int(d["stops"])
    travel_mm = int(round(d.get("travel_m", (stops - 1) * 3.2) * 1000))
    tot_h_mm = pit_mm + travel_mm + oh_mm

    is_steel = "Steel" in d["shaft_mat"] or "حديد" in d["shaft_mat"]
    is_tele = "تلسكوبي" in d["dtype"] or "Telescopic" in d["dtype"]
    is_semi = "نصف" in d["dtype"] or "Semi" in d["dtype"]
    is_180 = "180" in d["doors_cfg"] or "مقابل" in d["doors_cfg"]
    is_rear = "خلف" in d["cw"]
    is_right = "يمين" in d["cw"]

    wall_thick = int(d.get("wall_thick", 35))
    shoe_gap = int(d.get("shoe_gap", 10))
    sill_depth = int(d.get("sill_depth", 20 if is_semi else 35))
    run_gap = int(d.get("run_gap", 30))
    car_door_depth = int(d.get("car_door_depth", 90 if is_semi else 110))
    rough_margin = int(d.get("rough_margin", 160))
    cwt_zone = int(d.get("cwt_zone", 250))
    rear_safety = int(d.get("rear_safety", 260 if is_rear else 80))

    rail_heights = {"T75": 62, "T89": 62, "T90": 75, "T114": 89, "T127": 89}
    car_r_code = str(d.get("car_rail", "T90/B")).split("/")[0].strip()
    cwt_r_code = str(d.get("cwt_rail", "T75/B")).split("/")[0].strip()
    car_r_h = rail_heights.get(car_r_code, 75)
    cwt_r_h = rail_heights.get(cwt_r_code, 62)

    avail_w = sw_mm - (0 if is_rear else cwt_zone)
    min_bkt = 60
    max_cw = avail_w - 2 * (wall_thick + shoe_gap + car_r_h + min_bkt)
    cw_mm = min(int(round(d["cab_w"] * 10)), max(600, max_cw))
    door_op_mm = min(int(round(d["door_op"] * 10)), cw_mm)

    fgap = sill_depth + run_gap + car_door_depth
    if is_180:
        cd_mm = sd_mm - (2 * fgap)
        rgap = fgap
    else:
        max_cd = sd_mm - fgap - rear_safety
        cd_mm = min(int(round(d["cab_d"] * 10)), max(600, max_cd))
        rgap = sd_mm - fgap - cd_mm

    car_cx = (sw_mm / 2.0) if is_rear else ((avail_w / 2.0) if is_right else (cwt_zone + avail_w / 2.0))
    rail_offset = (cw_mm / 2.0) + wall_thick + shoe_gap
    rl_mm = car_cx - rail_offset
    rr_mm = car_cx + rail_offset
    car_dbg = int(round(rr_mm - rl_mm))
    bkt_l = int(round(rl_mm - car_r_h))
    bkt_r = int(round(sw_mm - rr_mm - car_r_h))

    jamb_l = int(round(car_cx - door_op_mm / 2.0))
    jamb_r = sw_mm - door_op_mm - jamb_l
    rough_w = door_op_mm + rough_margin

    cwt_dbg = min(int(cd_mm * 0.55), sd_mm - 360)
    cwt_top = int((sd_mm - cwt_dbg) / 2)
    cwt_bot = sd_mm - cwt_top - cwt_dbg
    if is_rear:
        gap_cwt = rgap - 130
    elif is_right:
        gap_cwt = int(round((sw_mm - (car_cx + cw_mm / 2.0 + wall_thick)) - 130))
    else:
        gap_cwt = int(round((car_cx - cw_mm / 2.0 - wall_thick) - 130))

    # === PAGE 1: CLIENT & CONTRACTOR SPEC SHEET ===
    draw_watermark(c, w, h, f_bold)
    draw_hf(c, w, h, f_reg, f_bold, 1, 3, "المواصفات الفنية المعتمدة واشتراطات تنفيذ البئر", f"{ref}-01")

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.roundRect(24, h - 126, w - 48, 46, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 10.0)
    c.drawRightString(w - 34, h - 95, ar(f"العميل / المشروع: {d['client']}"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 8.6)
    c.drawRightString(w - 34, h - 112, ar(f"الموقع: {d['location']}"))
    c.drawString(34, h - 95, ar(f"نوع البئر: {d['shaft_mat']}"))
    c.setFont("Helvetica-Bold", 8.2)
    c.drawString(34, h - 112, f"Total Shaft Height: {tot_h_mm} mm ({stops} Stops)")

    kw_est = round((d["load"] * float(str(d["speed"]).split()[0]) * 9.81) / 1600, 1)
    vent_cm2 = int(round((sw_mm * sd_mm * 0.01) / 100.0))
    d_lbl = "Semi-Auto Swing" if is_semi else ("2-Panel Telescopic" if is_tele else "2-Panel Center")
    rows = [
        [ar("ملاحظات فنية للموقع والمصنع"), ar("القيمة المعتمدة"), ar("البند الهندسي"), ar("م")],
        [ar("أبعاد صافية داخل البئر"), f"{sw_mm} x {sd_mm} mm", ar("مقاس البئر الداخلي"), "1"],
        [ar("أبعاد صافية داخل الكابينة"), f"{cw_mm} x {cd_mm} x 2200 mm", ar("مقاس الكابينة الداخلي"), "2"],
        [ar("للتصنيع بالورشة (شامل العزل)"), f"{cw_mm + 2*wall_thick} x {cd_mm + 2*wall_thick} mm", ar("المقاس الخارجي للكابينة"), "3"],
        [ar("تشغيل هادئ وتوقف ناعم"), f"{d['load']} kg ({d['prs']}P) | {d['speed']}", ar("الحمولة المقننة والسرعة"), "4"],
        [ar("تشطيب ستانلس ستيل"), f"{door_op_mm} x 2050 mm | {d_lbl}", ar("مقاس ونوع باب المصعد"), "5"],
        [ar("تُجهّز من مقاول البناء"), f"{rough_w} x 2200 mm", ar("الفتحة الإنشائية الخام للباب"), "6"],
        [ar("صافي أسفل البلاط وأعلى وقفة"), f"Pit: {pit_mm} mm | OH: {oh_mm} mm", ar("عمق الحفرة والارتفاع العلوي"), "7"],
        [ar("مسافة تباعد السكك والكونسولات"), f"DBG: {car_dbg}mm | BKT L:{bkt_l} R:{bkt_r}", ar("سكك وكونسولات الكابينة"), "8"],
        [ar("ماكينة جيرلس موفرة للطاقة"), f"~{kw_est} kW | 3Ph-380V-60Hz | 2:1", ar("قدرة الماكينة ونظام الجر"), "9"],
        [ar("أحمال التصميم على أرضية الحفرة"), f"R1 = {d['r1_kn']} kN | R2 = {d['r2_kn']} kN", ar("ردود الأفعال الإنشائية"), "10"],
    ]
    tbl = Table(rows, colWidths=(170, 175, 173, 28), rowHeights=24)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), f_bold),
        ("FONTNAME", (0, 1), (0, -1), f_reg),
        ("FONTNAME", (1, 1), (1, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 1), (2, -1), f_bold),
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
    c.setFont(f_bold, 9.2)
    c.drawRightString(w - 34, 255, ar("اشتراطات التنفيذ للمقاول قبل توريد وتركيب المصعد:"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 7.6)
    notes = [
        f"1. تجهيز الفتحة الإنشائية للأبواب بمقاس ({rough_w} مم عرض × 2200 مم ارتفاع من منسوب البلاط) لتفادي التكسير.",
        "2. الالتزام بشاقولية واستقامة جدران البئر بحد أقصى انحراف ±15 مم لكامل الارتفاع وعزل الحفرة مائياً.",
        "3. خلو بئر المصعد تماماً من أي مواسير مياه أو صرف صحي أو تمديدات كهربائية لا تخص المصعد.",
        "4. توفير قاطع كهربائي رئيسي 3 فاز (380 فولت / 60 هرتز) أعلى البئر مع خط تأريض مستقل ومعتمد.",
        f"5. توفير فتحة تهوية أعلى البئر بمساحة لا تقل عن {vent_cm2} سم² وخطاف تعليق بالسقف يتحمل 2000 كجم.",
    ]
    for i, n in enumerate(notes):
        c.drawRightString(w - 34, 237 - i * 17.5, ar(n))

    draw_clean_signatures(c, w, 52, f_reg, f_bold, d["client"])
    c.showPage()

    # === PAGE 2: WORKSHOP SHOP DRAWING PLAN (LANDSCAPE) ===
    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    draw_watermark(c, lw, lh, f_bold)
    draw_hf(c, lw, lh, f_reg, f_bold, 2, 3, "المسقط الأفقي التنفيذي والتصنيعي للبئر (Workshop Plan)", f"{ref}-02")
    bx, by, bw, bh = 24, 38, lw - 48, lh - 112
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.2)
    c.rect(bx, by, bw, bh)
    spec_w, tb_w = 175, 195
    spec_x, tb_x = bx, bx + bw - tb_w
    cad_x0, cad_w = spec_x + spec_w, tb_x - (spec_x + spec_w)

    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(spec_x, by + bh - 22, spec_w, 22, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.6)
    c.drawCentredString(spec_x + spec_w / 2, by + bh - 14, "FACTORY & SITE CUT-LIST (mm)")
    cut_items = [
        ("1. Shaft Clear (W x D)", f"{sw_mm} x {sd_mm} mm"),
        ("2. Car Clear (Inner)", f"{cw_mm} x {cd_mm} x 2200 mm"),
        ("3. Car Box (Factory Outer)", f"{cw_mm + 2*wall_thick} x {cd_mm + 2*wall_thick} mm"),
        ("4. Car Sling Frame", f"{car_dbg - 60} mm (DBG - 60)"),
        ("5. Door Clear Opening", f"{door_op_mm} x 2050 mm"),
        ("6. Civil Rough Opening", f"{rough_w} x 2200 mm"),
        ("7. Wall Jambs (L / R)", f"L: {jamb_l} mm | R: {jamb_r} mm"),
        ("8. Front Clearance Breakdown", f"{sill_depth}+{run_gap}+{car_door_depth} = {fgap} mm"),
        ("9. Car Guide Rail DBG", f"{car_dbg} mm ({d['car_rail']})"),
        ("10. Car Brackets (L / R)", f"L: {bkt_l} mm | R: {bkt_r} mm"),
        ("11. CWT DBG / Frame", f"DBG {cwt_dbg} | Frame {cwt_dbg - 40}"),
        ("12. Car-CWT Safety Gap", f"{max(50, gap_cwt)} mm (Min 50)"),
    ]
    ty = by + bh - 22
    for idx, (k, v) in enumerate(cut_items):
        rh = 24.5
        if idx % 2 == 1:
            c.setFillColor(colors.HexColor("#f8fafc"))
            c.rect(spec_x, ty - rh, spec_w, rh, fill=1, stroke=0)
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.line(spec_x, ty - rh, spec_x + spec_w, ty - rh)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 5.5)
        c.drawString(spec_x + 5, ty - 8.5, k)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 6.8)
        c.drawString(spec_x + 5, ty - 18.5, v)
        ty -= rh

    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.rect(tb_x, by, tb_w, bh, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(tb_x, by + bh - 26, tb_w, 26, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(tb_x + tb_w / 2, by + bh - 10, "ELEVATION TECH • KSA")
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.drawCentredString(tb_x + tb_w / 2, by + bh - 20, f"{'STEEL' if is_steel else 'CONC'} {sw_mm}.{sd_mm}.{cw_mm}.{cd_mm}")

    def tb_r(yt, hr, l1, v1, l2=None, v2=None):
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.line(tb_x, yt - hr, tb_x + tb_w, yt - hr)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 5.4)
        c.drawString(tb_x + 5, yt - 8, l1)
        c.setFillColor(colors.HexColor("#0f172a"))
        ha1 = any("\u0600" <= ch <= "\u06FF" for ch in str(v1))
        c.setFont(f_bold if ha1 else "Helvetica-Bold", 6.6)
        c.drawString(tb_x + 5, yt - 17, ar(str(v1)) if ha1 else str(v1))
        if l2:
            mid = tb_x + tb_w / 2
            c.line(mid, yt, mid, yt - hr)
            c.setFillColor(colors.HexColor("#475569"))
            c.setFont("Helvetica-Bold", 5.4)
            c.drawString(mid + 5, yt - 8, l2)
            c.setFillColor(colors.HexColor("#0f172a"))
            ha2 = any("\u0600" <= ch <= "\u06FF" for ch in str(v2))
            c.setFont(f_bold if ha2 else "Helvetica-Bold", 6.6)
            c.drawString(mid + 5, yt - 17, ar(str(v2)) if ha2 else str(v2))

    yc = by + bh - 26
    tb_r(yc, 21, "PROJECT / CLIENT", d["client"][:25]); yc -= 21
    tb_r(yc, 21, "LOCATION", d["location"][:25]); yc -= 21
    tb_r(yc, 21, "DATE", datetime.now().strftime("%d/%m/%Y"), "SCALE", "1 : 20"); yc -= 21
    tb_r(yc, 21, "CAPACITY", f"{d['load']} KG ({d['prs']}P)", "SPEED / STOPS", f"{d['speed']} | {stops}F"); yc -= 21
    tb_r(yc, 21, "DRIVE / ROPING", f"{str(d['m_type']).split()[0]} | 2:1", "DOOR", d_lbl[:14]); yc -= 21
    tb_r(yc, 21, "OH / PIT (mm)", f"{oh_mm} / {pit_mm}", "DWG NO", f"{ref}-02"); yc -= 21
    c.setFillColor(colors.HexColor("#f0f9ff"))
    c.rect(tb_x, yc - 52, tb_w, 52, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 6.0)
    c.drawString(tb_x + 5, yc - 10, "CLIENT / SITE APPROVAL:")
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica", 5.6)
    c.drawString(tb_x + 5, yc - 22, "[  ] APPROVED FOR FABRICATION")
    c.drawString(tb_x + 5, yc - 34, "Name: _________")
    c.drawString(tb_x + 5, yc - 46, "Sign / Date: _______")
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 6.5)
    c.drawCentredString(tb_x + tb_w / 2, by + 6, "Eng. Bahaa Mansour • Elevation Tech")
    sc = min((cad_w - 115.0) / max(1, sw_mm), (bh - 110.0) / max(1, sd_mm))
    W, D = sw_mm * sc, sd_mm * sc
    ox, oy = cad_x0 + (cad_w - W) / 2.0, by + (bh - D) / 2.0
    wt = 10 if is_steel else 12

    if is_steel:
        c.setFillColor(colors.HexColor("#e0f2fe"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.setLineWidth(1.0)
        c.rect(ox - 5, oy - 5, W + 10, D + 10, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        for sx_c in [ox - 10, ox + W]:
            for sy_c in [oy - 10, oy + D]:
                c.rect(sx_c, sy_c, 10, 10, fill=1, stroke=1)
                c.line(sx_c, sy_c, sx_c + 10, sy_c + 10)
    else:
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1.2)
        c.rect(ox - wt, oy - wt, W + wt * 2, D + wt * 2, fill=1, stroke=1)
        c.saveState()
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.35)
        for hx in range(int(ox - wt), int(ox + W + wt), 7):
            c.line(hx, oy - wt, hx + 5, oy)
            c.line(hx, oy + D, hx + 5, oy + D + wt)
        c.restoreState()
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)

    cx = ox + (car_cx - cw_mm / 2.0) * sc
    cy = oy + fgap * sc
    cw_p, cd_p = cw_mm * sc, cd_mm * sc
    dop_p = door_op_mm * sc
    cl_x = ox + car_cx * sc
    ry = cy + cd_p / 2.0

    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setStrokeColor(colors.HexColor("#334155"))
    c.rect(cx - 4, ry - 4, cw_p + 8, 8, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.3)
    c.rect(cx, cy, cw_p, cd_p, fill=1, stroke=1)
    c.setLineWidth(0.5)
    c.rect(cx + 3, cy + 3, cw_p - 6, cd_p - 6, fill=0, stroke=1)

    c.saveState()
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setDash(5, 3)
    c.line(cl_x, oy - wt - 4, cl_x, oy + D + wt + 4)
    c.line(ox - wt - 4, ry, ox + W + wt + 4, ry)
    c.restoreState()

    dim_h(c, cx + 3, cx + cw_p - 3, cy + cd_p * 0.72, f"CW {cw_mm}", "#dc2626", above=True)
    dim_v(c, cy + 3, cy + cd_p - 3, cx + cw_p * 0.76, f"CD {cd_mm}", "#dc2626", left=False)

    rl_x, rr_x = ox + rl_mm * sc, ox + rr_mm * sc
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.rect(ox, ry - 3.5, max(3, rl_x - ox - 2), 7, fill=1, stroke=1)
    c.rect(rr_x + 2, ry - 3.5, max(3, (ox + W) - (rr_x + 2)), 7, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(rl_x - 2, ry - 4, 2, 8, fill=1, stroke=0)
    c.rect(rl_x, ry - 1.5, 5, 3, fill=1, stroke=0)
    c.rect(rr_x, ry - 4, 2, 8, fill=1, stroke=0)
    c.rect(rr_x - 5, ry - 1.5, 5, 3, fill=1, stroke=0)

    if not is_rear:
        cwt_x = (ox + W - 13) if is_right else (ox + 5)
        cwt_h = cwt_dbg * sc
        cy1, cy2 = ry - cwt_h / 2.0, ry + cwt_h / 2.0
        c.setFillColor(colors.HexColor("#64748b"))
        c.rect(cwt_x, cy1, 8, cwt_h, fill=1, stroke=1)
        wx = (ox + W) if is_right else ox
        for ty_b in [cy1 - 3, cy2 + 3]:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(min(wx, cwt_x), ty_b - 2, abs(cwt_x - wx) + 8, 4, fill=1, stroke=1)
        dim_v(c, cy2, oy + D, ox - wt - 9, f"{cwt_top}", "#0f172a", left=True, ext_x=ox)
        dim_v(c, cy1, cy2, ox - wt - 9, f"CW DBG {cwt_dbg}", "#1e3a8a", left=True, ext_x=cwt_x)
        dim_v(c, oy, cy1, ox - wt - 9, f"{cwt_bot}", "#0f172a", left=True, ext_x=ox)
        dim_v(c, oy, oy + D, ox - wt - 21, f"GAP {max(50, gap_cwt)} mm", "#dc2626", left=True)
    else:
        cwt_w = cw_p * 0.6
        c.setFillColor(colors.HexColor("#64748b"))
        c.rect(cl_x - cwt_w / 2.0, oy + D - 15, cwt_w, 8, fill=1, stroke=1)

    def draw_door(dy, top=False):
        dx = cl_x - dop_p / 2.0
        y_wall = dy if top else dy - wt
        c.setFillColor(colors.white)
        c.rect(dx, y_wall, dop_p, wt, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#334155"))
        c.rect(dx - 4, y_wall, 4, wt, fill=1, stroke=1)
        c.rect(dx + dop_p, y_wall, 4, wt, fill=1, stroke=1)
        y_ld = (dy + 1) if top else (dy - 6)
        c.setFillColor(colors.HexColor("#f59e0b" if is_semi else "#10b981"))
        c.rect(dx, y_ld, dop_p, 5, fill=1, stroke=1)
        y_cd = (cy + cd_p + 1) if top else (cy - 6)
        p_l = (dop_p * 0.1) if is_tele else (dop_p * 0.28)
        p_r = (dop_p * 0.45) if is_tele else (dop_p * 0.28)
        c.setFillColor(colors.HexColor("#0284c7"))
        c.rect(dx - p_l, y_cd, dop_p + p_l + p_r, 5, fill=1, stroke=1)

    draw_door(oy, top=False)
    if is_180:
        draw_door(oy + D, top=True)

    sx_d = cl_x - dop_p / 2.0
    ro_p = rough_w * sc
    dim_h(c, ox, rl_x, oy + D + wt + 9, f"BKT {bkt_l}", "#1e3a8a", above=True, ext_y=oy + D)
    dim_h(c, rl_x, rr_x, oy + D + wt + 9, f"DBG {car_dbg}", "#1e3a8a", above=True, ext_y=oy + D)
    dim_h(c, rr_x, ox + W, oy + D + wt + 9, f"BKT {bkt_r}", "#1e3a8a", above=True, ext_y=oy + D)
    dim_h(c, cx - 2, cx + cw_p + 2, oy + D + wt + 21, f"CAR OUTER {cw_mm + 2*wall_thick} mm", "#475569", above=True, ext_y=cy + cd_p)
    dim_h(c, ox, cl_x, oy + D + wt + 33, f"CAR CL {int(round(car_cx))} mm", "#0284c7", above=True, ext_y=oy + D)

    dim_h(c, ox, sx_d, oy - wt - 9, f"{jamb_l}", "#0f172a", above=False, ext_y=oy - wt)
    dim_h(c, sx_d, sx_d + dop_p, oy - wt - 9, f"OP {door_op_mm}", "#059669", above=False)
    dim_h(c, sx_d + dop_p, ox + W, oy - wt - 9, f"{jamb_r}", "#0f172a", above=False, ext_y=oy - wt)
    dim_h(c, cl_x - ro_p / 2.0, cl_x + ro_p / 2.0, oy - wt - 21, f"ROUGH OP {rough_w} mm", "#dc2626", above=False)
    dim_h(c, ox, ox + W, oy - wt - 33, f"SHAFT WIDTH {sw_mm} mm", "#0284c7", above=False, ext_y=oy - wt)

    dim_v(c, oy, cy, ox + W + wt + 9, f"{fgap}", "#475569", left=False, ext_x=ox + W)
    dim_v(c, cy, cy + cd_p, ox + W + wt + 9, f"OUTER D {cd_mm + 2*wall_thick}", "#0f172a", left=False, ext_x=cx + cw_p)
    dim_v(c, cy + cd_p, oy + D, ox + W + wt + 9, f"{rgap}", "#475569", left=False, ext_x=ox + W)
    dim_v(c, oy, oy + D, ox + W + wt + 21, f"SHAFT DEPTH {sd_mm} mm", "#0284c7", left=False, ext_x=ox + W)
    c.showPage()

    # === PAGE 3: VERTICAL SECTION & BOM ===
    c.setPageSize(A4)
    draw_watermark(c, w, h, f_bold)
    draw_hf(c, w, h, f_reg, f_bold, 3, 3, "المقطع الرأسي وجدول تقطيع السكك والكونسولات", f"{ref}-03")
    sx, sw_3 = 165, 180
    yp_bot, pit_h = 272, 48
    y_flg = yp_bot + pit_h
    fl_h = min(66, int(280 / max(1, stops - 1)))
    y_flt = y_flg + (stops - 1) * fl_h
    y_top = y_flt + 76

    c.setFillColor(colors.HexColor("#f0f9ff" if is_steel else "#e2e8f0"))
    c.setStrokeColor(colors.HexColor("#0284c7" if is_steel else "#0f172a"))
    c.rect(sx - 10, yp_bot - 10, sw_3 + 20, y_top - yp_bot + 20, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.rect(sx, yp_bot, sw_3, y_top - yp_bot, fill=1, stroke=1)

    cwt_sx, car_sx = sx + 24, sx + sw_3 / 2 + 12
    c.setStrokeColor(colors.HexColor("#475569"))
    c.setLineWidth(1.2)
    c.line(cwt_sx, yp_bot + 1, cwt_sx, y_top - 22)
    c.line(car_sx, yp_bot + 1, car_sx, y_top - 22)
    for by_p in range(int(yp_bot + 14), int(y_top - 24), 32):
        c.setFillColor(colors.HexColor("#64748b"))
        c.rect(sx, by_p, 24, 3, fill=1, stroke=0)
        c.rect(car_sx, by_p, sx + sw_3 - car_sx, 3, fill=1, stroke=0)

    c.setFillColor(colors.HexColor("#0f172a"))
    c.roundRect(sx + 12, y_top - 22, sw_3 - 24, 17, 3, fill=1, stroke=0)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.2)
    c.drawCentredString(sx + sw_3 / 2, y_top - 16, "GEARLESS MACHINE & SHEAVE")
    c.setStrokeColor(colors.HexColor("#dc2626"))
    c.setLineWidth(0.9)
    c.line(cwt_sx, y_top - 22, cwt_sx, yp_bot + 85)
    c.line(car_sx, y_top - 22, car_sx, y_flt + 50)

    c.setFillColor(colors.HexColor("#64748b"))
    c.rect(cwt_sx - 6, yp_bot + 35, 12, 50, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#f59e0b"))
    c.rect(car_sx - 6, yp_bot + 1, 12, 14, fill=1, stroke=1)
    c.rect(cwt_sx - 5, yp_bot + 1, 10, 12, fill=1, stroke=1)

    f_names = ["الدور الأرضي", "الدور الأول", "الدور الثاني", "الدور الثالث", "الدور الرابع", "الدور الخامس"]
    for i in range(stops):
        fy = y_flg + i * fl_h
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.rect(sx + sw_3 + 10, fy - 5, 75, 6, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#bae6fd"))
        c.rect(sx + sw_3 - 3, fy + 1, 8, 38, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bold, 7.5)
        c.drawCentredString(sx + sw_3 + 47, fy + 8, ar(f_names[i] if i < len(f_names) else f"F{i}"))
        if is_180:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(sx - 85, fy - 5, 75, 6, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#bbf7d0"))
            c.rect(sx - 5, fy + 1, 8, 38, fill=1, stroke=1)

    cw3, ch3 = 78, 46
    cx3, cy3 = car_sx - cw3 / 2, y_flt + 3
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.rect(cx3, cy3, cw3, ch3, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(cx3 + cw3 / 2, cy3 + 25, f"{d['load']} KG ({d['prs']}P)")
    c.setFont("Helvetica", 6.0)
    c.drawCentredString(cx3 + cw3 / 2, cy3 + 13, "CH 2200 | OPH 2050")

    dx1 = sx - 94 if is_180 else sx - 20
    dim_v(c, yp_bot, y_flg, dx1, f"PIT {pit_mm}", "#dc2626", left=True, ext_x=sx)
    dim_v(c, y_flg, y_flt, dx1, f"TRAVEL {travel_mm}", "#0f172a", left=True, ext_x=sx)
    dim_v(c, y_flt, y_top, dx1, f"OH {oh_mm}", "#0284c7", left=True, ext_x=sx)
    dim_v(c, yp_bot, y_top, dx1 - 14, f"TOTAL H {tot_h_mm} mm", "#1e3a8a", left=True, ext_x=sx)

    rrun = tot_h_mm - 120
    b5, rem = rrun // 5000, rrun % 5000
    bkt_n = math.ceil(rrun / 2000) + 1
    bom = [
        [ar("الكمية والمقاس للمصنع والموقع"), ar("بند التوريد والتركيب (BOM)")],
        [f"2 Lines x ({b5}x 5000mm + 1x {rem}mm) - {d['car_rail']}", ar("سكك توجيه الكابينة (Car Rails)")],
        [f"2 Lines x ({b5}x 5000mm + 1x {rem}mm) - {d['cwt_rail']}", ar("سكك توجيه الثقل (CWT Rails)")],
        [f"Car: {bkt_n*2} pcs | CWT: {bkt_n*2} pcs (Max Pitch 2000mm)", ar("كونسولات التثبيت (1st @ 300mm)")],
        [f"Ropes: ~{int((tot_h_mm*2.3)/1000)}m/line | Flex Cable: ~{int((tot_h_mm*0.65)/1000)}m", ar("أطوال الحبال والكابل المرن")],
    ]
    bt = Table(bom, colWidths=(316, 230), rowHeights=21)
    bt.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0f172a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), f_bold),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (1, 1), (1, -1), f_reg),
        ("FONTSIZE", (0, 0), (-1, -1), 8.0),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#94a3b8")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    bt.wrapOn(c, w, h)
    bt.drawOn(c, 24, 142)

    draw_clean_signatures(c, w, 52, f_reg, f_bold, d["client"])
    c.showPage()
    c.save()
    buf.seek(0)
    return buf
    
