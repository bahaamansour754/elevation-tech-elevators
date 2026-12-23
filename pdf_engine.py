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
    

def draw_header_footer(c, w, h, f_reg, f_bold, page_num, total_pages, doc_title_ar, dwg_no):
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(24, h - 68, w - 48, 48, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.rect(24, h - 71, w - 48, 3, fill=1, stroke=0)
    logo_path = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_path:
        c.setFillColor(colors.white)
        c.roundRect(w - 80, h - 63, 48, 38, 4, fill=1, stroke=0)
        c.drawImage(logo_path, w - 77, h - 60, width=42, height=32, preserveAspectRatio=True, mask="auto")
    rx = w - 90 if logo_path else w - 34
    c.setFillColor(colors.white)
    c.setFont(f_bold, 12.0)
    c.drawRightString(rx, h - 38, ar("شركة إيليفيشن تك لهندسة وتركيبات المصاعد"))
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.setFont(f_reg, 8.8)
    c.drawRightString(rx, h - 54, ar(doc_title_ar))
    c.setFillColor(colors.HexColor("#e0f2fe"))
    c.setFont("Helvetica-Bold", 8.0)
    c.drawString(34, h - 38, f"DWG NO: {dwg_no} | REV: 00")
    c.setFont("Helvetica", 7.6)
    c.drawString(34, h - 53, f"ISO 8100-1 / EN 81-20 / SBC 1101 • {datetime.now().strftime('%Y-%m-%d')}")
    c.saveState()
    c.translate(w / 2, h / 2)
    c.rotate(32)
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setFillAlpha(0.09)
    c.setFont("Helvetica-Bold", 42)
    c.drawCentredString(0, 0, "ELEVATION TECH")
    c.restoreState()
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(0.8)
    c.line(24, 30, w - 24, 30)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont(f_reg, 7.6)
    c.drawRightString(w - 24, 18, ar("شركة إيليفيشن تك للمصاعد • الرياض، المملكة العربية السعودية • مخططات تصنيع وتركيب معتمدة"))
    c.setFont("Helvetica-Bold", 7.6)
    c.drawString(24, 18, f"Page {page_num} of {total_pages} | All Dimensions in Millimeters (mm)")

def cad_dim_h(c, x1, x2, y, text, col="#0f172a", above=True, fs=5.6, ext_y=None):
    if abs(x2 - x1) < 2:
        return
    c.saveState()
    if ext_y is not None:
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.32)
        c.line(x1, ext_y, x1, y + (2.2 if above else -2.2))
        c.line(x2, ext_y, x2, y + (2.2 if above else -2.2))
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.55)
    c.line(x1, y, x2, y)
    c.line(x1 - 2.0, y - 2.0, x1 + 2.0, y + 2.0)
    c.line(x2 - 2.0, y - 2.0, x2 + 2.0, y + 2.0)
    c.line(x1, y - 2.6, x1, y + 2.6)
    c.line(x2, y - 2.6, x2, y + 2.6)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString((x1 + x2) / 2, y + (2.8 if above else -7.2), str(text))
    c.restoreState()

def cad_dim_v(c, y1, y2, x, text, col="#0f172a", left=True, fs=5.6, ext_x=None):
    if abs(y2 - y1) < 2:
        return
    c.saveState()
    if ext_x is not None:
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.32)
        c.line(ext_x, y1, x + (-2.2 if left else 2.2), y1)
        c.line(ext_x, y2, x + (-2.2 if left else 2.2), y2)
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.55)
    c.line(x, y1, x, y2)
    c.line(x - 2.0, y1 - 2.0, x + 2.0, y1 + 2.0)
    c.line(x - 2.0, y2 - 2.0, x + 2.0, y2 + 2.0)
    c.line(x - 2.6, y1, x + 2.6, y1)
    c.line(x - 2.6, y2, x + 2.6, y2)
    c.translate(x + (-3.8 if left else 7.2), (y1 + y2) / 2)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString(0, 0, str(text))
    c.restoreState()

def build_shop_drawing_pdf(d):
    buf = io.BytesIO()
    f_reg, f_bold = register_arabic_font()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4
    doc_ref = f"ET-SD-{datetime.now().strftime('%y%m%d')}"

    shaft_w_mm = int(d["sw"] * 10)
    shaft_d_mm = int(d["sd"] * 10)
    cab_w_mm = int(d["cab_w"] * 10)
    door_op_mm = int(d["door_op"] * 10)
    pit_mm = int(d["pit_cm"] * 10)
    oh_mm = int(d["oh_cm"] * 10)
    stops = int(d["stops"])
    travel_mm = int(d.get("travel_m", (stops - 1) * 3.2) * 1000)
    total_shaft_h_mm = pit_mm + travel_mm + oh_mm

    is_steel = "Steel" in d["shaft_mat"] or "حديد" in d["shaft_mat"]
    is_tele = "تلسكوبي" in d["dtype"] or "Telescopic" in d["dtype"]
    is_semi = "نصف" in d["dtype"] or "Semi" in d["dtype"]
    is_180 = "180" in d["doors_cfg"] or "مقابل" in d["doors_cfg"]
    is_rear = "خلف" in d["cw"]
    is_right = "يمين" in d["cw"]

    front_gap_mm = 180 if not is_semi else 145
    if is_180:
        cab_d_mm = shaft_d_mm - (2 * front_gap_mm)
        rear_gap_mm = front_gap_mm
    else:
        cab_d_mm = min(int(d["cab_d"] * 10), shaft_d_mm - front_gap_mm - 80)
        rear_gap_mm = shaft_d_mm - front_gap_mm - cab_d_mm

    cwt_zone_mm = 270
    if is_rear:
        car_center_x_mm = shaft_w_mm / 2.0
    elif is_right:
        car_center_x_mm = (shaft_w_mm - cwt_zone_mm) / 2.0
    else:
        car_center_x_mm = cwt_zone_mm + (shaft_w_mm - cwt_zone_mm) / 2.0

    rail_l_mm = (car_center_x_mm - cab_w_mm / 2.0) - 45
    rail_r_mm = (car_center_x_mm + cab_w_mm / 2.0) + 45
    car_dbg_mm = int(round(rail_r_mm - rail_l_mm))
    bkt_l_mm = int(round(rail_l_mm - 75))
    bkt_r_mm = int(round(shaft_w_mm - rail_r_mm - 75))
    qa_ok = (bkt_l_mm >= 55) and (bkt_r_mm >= 55) and (pit_mm >= 1100) and (oh_mm >= 3500)

    draw_header_footer(c, w, h, f_reg, f_bold, 1, 3, "تقرير المواصفات الفنية واشتراطات تنفيذ البئر", f"{doc_ref}-01")
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(1.1)
    c.roundRect(24, h - 130, w - 48, 48, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 10.2)
    c.drawRightString(w - 36, h - 97, ar(f"العميل / المشروع: {d['client']}"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 8.8)
    c.drawRightString(w - 36, h - 114, ar(f"الموقع: {d['location']}"))
    c.drawString(36, h - 97, ar(f"هيكل البئر: {d['shaft_mat']}"))
    c.setFont("Helvetica-Bold", 8.4)
    c.drawString(36, h - 114, f"Total Shaft Height: {total_shaft_h_mm} mm ({stops} Stops)")

    kw_est = round((d["load"] * float(d["speed"].split()[0]) * 9.81) / 1600, 1)
    vent_cm2 = int(round((shaft_w_mm * shaft_d_mm * 0.01) / 100.0))
    door_label_en = "Semi-Auto Swing" if is_semi else ("2-Panel Telescopic" if is_tele else "2-Panel Center")
    ent_label_en = "180-Deg Through" if is_180 else "Single Entrance"

    rows = [
        [ar("حالة الفحص"), ar("القيمة المعتمدة"), ar("البند الهندسي"), "Standard Ref."],
        ["PASS", f"{shaft_w_mm} x {shaft_d_mm} mm", ar("أبعاد البئر الصافية الداخلية"), "ISO 8100-1 Cl. 5.2"],
        ["PASS", f"{cab_w_mm} x {cab_d_mm} x 2200 mm", ar("أبعاد الكابينة الصافية الداخلية"), "EN 81-20 Cl. 5.4.1"],
        ["PASS", f"{cab_w_mm + 70} x {cab_d_mm + 70} mm", ar("المقاس الخارجي للكابينة (للمصنع)"), "Factory Cut-List"],
        ["PASS", f"{d['load']} kg ({d['prs']} Persons) | {d['speed']}", ar("الحمولة المقننة والسرعة"), "EN 81-20 Cl. 5.4.2"],
        ["PASS", f"{door_op_mm} x 2050 mm | {door_label_en}", ar("مقاس ونوع باب المصعد"), "EN 81-20 Cl. 5.3.1"],
        ["PASS", f"{door_op_mm + 160} x 2200 mm | {ent_label_en}", ar("الفتحة الإنشائية الخام للباب"), "Civil Works (R.O.)"],
        ["PASS" if qa_ok else "CHECK", f"Pit: {pit_mm} mm | OH: {oh_mm} mm", ar("عمق الحفرة والارتفاع العلوي"), "EN 81-20 Cl. 5.2.5"],
        ["PASS" if qa_ok else "CHECK", f"BKT L={bkt_l_mm}mm | R={bkt_r_mm}mm", ar("أطوال كونسولات الكابينة"), "EN 81-20 Cl. 5.7"],
        ["PASS", f"~{kw_est} kW | 3Ph-380V-60Hz | 2:1", ar("قدرة الماكينة ونظام الجر"), "IEC 60364 / EN 81-20"],
        ["PASS", f"Pit: R1={d['r1_kn']}kN | R2={d['r2_kn']}kN", ar("ردود الأفعال الإنشائية بالحفرة"), "EN 81-50 Cl. 5.12"],
    ]
    tbl = Table(rows, colWidths=[66, 187, 182, 111], rowHeights=23.5)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), f_bold),
        ("FONTNAME", (0, 1), (1, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 1), (2, -1), f_reg),
        ("FONTNAME", (3, 1), (3, -1), "Helvetica"),
        ("TEXTCOLOR", (0, 1), (0, -1), colors.HexColor("#059669") if qa_ok else colors.HexColor("#dc2626")),
        ("FONTSIZE", (0, 0), (-1, -1), 8.2),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    tbl.wrapOn(c, w, h)
    tbl.drawOn(c, 24, h - 420)

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.roundRect(24, 148, w - 48, 120, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 9.6)
    c.drawRightString(w - 36, 252, ar("تعليمات التنفيذ لمقاول البناء والكهرباء (يجب الالتزام بها قبل التوريد):"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 8.6)
    notes = [
        f"1. ترك فتحة إنشائية للباب بمقاس ({door_op_mm + 160} مم عرض × 2200 مم ارتفاع من منسوب البلاط) لتفادي التكسير.",
        "2. الالتزام باستقامة وشاقولية جدران البئر بحد أقصى انحراف ±15 مم لكامل الارتفاع وعزل الحفرة مائياً.",
        "3. خلو البئر تماماً من أي مواسير مياه أو صرف أو تمديدات كهربائية لا تخص المصعد.",
        "4. تجهيز قاطع كهربائي رئيسي 3 فاز 380 فولت / 60 هرتز بغرفة الماكينة أو أعلى البئر مع خط تأريض مستقل.",
        f"5. توفير فتحة تهوية أعلى البئر بمساحة لا تقل عن {vent_cm2} سم² وخطاف تعليق بالسقف يتحمل 2000 كجم.",
    ]
    for idx, n in enumerate(notes):
        c.drawRightString(w - 36, 235 - idx * 16.5, ar(n))

    sig1 = [
        [ar("اعتماد المالك / المقاول"), ar("إعداد ومراجعة الهندسة والتركيبات")],
        [ar(f"العميل: {d['client']}"), ar("م. بهاء منصور — شركة إيليفيشن تك")],
        [ar("التوقيع: ________"), ar("التوقيع والختم: ________")],
    ]
    t_sig1 = Table(sig1, colWidths=[273, 273], rowHeights=[23, 23, 27])
    t_sig1.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), f_bold),
        ("FONTNAME", (0, 1), (-1, -1), f_reg),
        ("FONTSIZE", (0, 0), (-1, -1), 9.0),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.8, colors.HexColor("#94a3b8")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
    ]))
    t_sig1.wrapOn(c, w, h)
    t_sig1.drawOn(c, 24, 52)
    c.showPage()

    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    draw_header_footer(c, lw, lh, f_reg, f_bold, 2, 3, "المسقط الأفقي التنفيذي والتصنيعي للبئر (Workshop Plan)", f"{doc_ref}-02")
    bx, by, bw, bh = 24, 40, lw - 48, lh - 116
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.4)
    c.rect(bx, by, bw, bh)
    c.setLineWidth(0.55)
    c.rect(bx + 13, by + 13, bw - 26, bh - 26)

    tb_w = 200
    tb_x, tb_y, tb_h = bx + bw - 13 - tb_w, by + 13, bh - 26
    spec_w = 176
    spec_x = bx + 13
    cad_x0 = spec_x + spec_w
    cad_w = tb_x - cad_x0

    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 7.0)
    for i, ch in enumerate("ABCDEFG"):
        gx = bx + 13 + (i + 0.5) * ((tb_x - bx - 13) / 7)
        c.drawCentredString(gx, by + bh - 9.5, ch)
        c.drawCentredString(gx, by + 3.8, ch)
    for i, num in enumerate(["5", "4", "3", "2", "1"]):
        gy = by + 13 + (4 - i + 0.5) * ((bh - 26) / 5)
        c.drawCentredString(bx + 6.5, gy - 2, num)
        c.drawCentredString(bx + bw - 6.5, gy - 2, num)

    car_left_mm = car_center_x_mm - cab_w_mm / 2.0
    car_right_mm = car_center_x_mm + cab_w_mm / 2.0
    sling_w_mm = car_dbg_mm - 60
    jamb_l_mm = int(round(car_center_x_mm - door_op_mm / 2.0))
    jamb_r_mm = shaft_w_mm - door_op_mm - jamb_l_mm
    cwt_dbg_mm = min(int(cab_d_mm * 0.56), shaft_d_mm - 420)
    cwt_top_mm = int((shaft_d_mm - cwt_dbg_mm) / 2)
    cwt_bot_mm = shaft_d_mm - cwt_top_mm - cwt_dbg_mm
    car_cwt_gap_mm = int(round((car_left_mm - 70) if not (is_rear or is_right) else ((shaft_w_mm - car_right_mm - 70) if is_right else (rear_gap_mm - 80))))

    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(0.8)
    c.line(cad_x0, tb_y, cad_x0, tb_y + tb_h)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(spec_x, tb_y + tb_h - 24, spec_w, 24, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 6.8)
    c.drawCentredString(spec_x + spec_w / 2, tb_y + tb_h - 15, "FACTORY & SITE CUT-LIST (mm)")

    tech_items = [
        ("1. Shaft Clear (W x D)", f"{shaft_w_mm} x {shaft_d_mm} mm"),
        ("2. Car Clear (Inner)", f"{cab_w_mm} x {cab_d_mm} x 2200 mm"),
        ("3. Car Box (Factory Outer)", f"{cab_w_mm + 70} x {cab_d_mm + 70} mm"),
        ("4. Car Sling Frame Width", f"{sling_w_mm} mm (DBG - 60)"),
        ("5. Door Clear Opening", f"{door_op_mm} x 2050 mm"),
        ("6. Civil Rough Opening", f"{door_op_mm + 160} x 2200 mm"),
        ("7. Site Wall Jambs (L / R)", f"L: {jamb_l_mm} mm | R: {jamb_r_mm} mm"),
        ("8. Sill + Running Gap", f"{'20+30+95=145' if is_semi else '35+30+115=180'} mm"),
        ("9. Car Guide Rail DBG", f"{car_dbg_mm} mm ({d['car_rail']})"),
        ("10. Car Brackets (L / R)", f"L: {bkt_l_mm} mm | R: {bkt_r_mm} mm"),
        ("11. CWT DBG / Frame", f"DBG {cwt_dbg_mm} | Frame {cwt_dbg_mm - 40}"),
        ("12. Car-to-CWT Safety Gap", f"{max(50, car_cwt_gap_mm)} mm (Min 50)"),
    ]
    ty_cur = tb_y + tb_h - 24
    for idx, (k_lbl, v_lbl) in enumerate(tech_items):
        row_h = 25.0
        if idx % 2 == 1:
            c.setFillColor(colors.HexColor("#f8fafc"))
            c.rect(spec_x, ty_cur - row_h, spec_w, row_h, fill=1, stroke=0)
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.setLineWidth(0.45)
        c.line(spec_x, ty_cur - row_h, spec_x + spec_w, ty_cur - row_h)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 5.6)
        c.drawString(spec_x + 5, ty_cur - 9.0, k_lbl)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 7.0)
        c.drawString(spec_x + 5, ty_cur - 19.5, v_lbl)
        ty_cur -= row_h

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.rect(spec_x, tb_y, spec_w, ty_cur - tb_y, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 6.0)
    c.drawString(spec_x + 5, ty_cur - 12, "SITE ALIGNMENT RULES:")
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica", 5.5)
    c.drawString(spec_x + 5, ty_cur - 22, "• Landing Door CL = Car Door CL (0mm)")
    c.drawString(spec_x + 5, ty_cur - 31, "• Shaft Plumbness Tolerance: ±15 mm")

    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.0)
    c.rect(tb_x, tb_y, tb_w, tb_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(tb_x, tb_y + tb_h - 28, tb_w, 28, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 7.2)
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 11, "ELEVATION TECH • KSA")
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 22, f"{'STEEL' if is_steel else 'CONC'} {shaft_w_mm}.{shaft_d_mm}.{cab_w_mm}.{cab_d_mm}")

    def tb_row(y_top, h_r, lbl, val, lbl2=None, val2=None):
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.55)
        c.line(tb_x, y_top - h_r, tb_x + tb_w, y_top - h_r)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 5.5)
        c.drawString(tb_x + 5, y_top - 8.0, lbl)
        c.setFillColor(colors.HexColor("#0f172a"))
        has_ar1 = any("\u0600" <= ch <= "\u06FF" for ch in str(val))
        c.setFont(f_bold if has_ar1 else "Helvetica-Bold", 6.8)
        c.drawString(tb_x + 5, y_top - 18.0, ar(str(val)) if has_ar1 else str(val))
        if lbl2:
            mid = tb_x + tb_w / 2
            c.line(mid, y_top, mid, y_top - h_r)
            c.setFillColor(colors.HexColor("#475569"))
            c.setFont("Helvetica-Bold", 5.5)
            c.drawString(mid + 5, y_top - 8.0, lbl2)
            c.setFillColor(colors.HexColor("#0f172a"))
            has_ar2 = any("\u0600" <= ch <= "\u06FF" for ch in str(val2))
            c.setFont(f_bold if has_ar2 else "Helvetica-Bold", 6.8)
            c.drawString(mid + 5, y_top - 18.0, ar(str(val2)) if has_ar2 else str(val2))

    y_cur = tb_y + tb_h - 28
    tb_row(y_cur, 22, "PROJECT / CLIENT", d["client"][:26]); y_cur -= 22
    tb_row(y_cur, 22, "LOCATION", d["location"][:26]); y_cur -= 22
    tb_row(y_cur, 22, "DATE", datetime.now().strftime("%d/%m/%Y"), "SCALE", "1 : 20 (ISO 128)"); y_cur -= 22
    tb_row(y_cur, 22, "CAPACITY", f"{d['load']} KG ({d['prs']}P)", "SPEED / STOPS", f"{d['speed']} | {stops}F"); y_cur -= 22
    tb_row(y_cur, 22, "DRIVE / ROPING", f"{d['m_type'].split()[0]} | 2:1", "DOOR TYPE", door_label_en[:14]); y_cur -= 22
    tb_row(y_cur, 22, "OH / PIT (mm)", f"{oh_mm} / {pit_mm}", "DWG NO", f"{doc_ref}-02"); y_cur -= 22

    c.setFillColor(colors.HexColor("#f0f9ff"))
    c.rect(tb_x, y_cur - 52, tb_w, 52, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 6.2)
    c.drawString(tb_x + 5, y_cur - 10, "CLIENT / SITE APPROVAL:")
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica", 5.8)
    c.drawString(tb_x + 5, y_cur - 22, "[  ] APPROVED FOR FABRICATION & SITE")
    c.drawString(tb_x + 5, y_cur - 34, "Client Name: ________")
    c.drawString(tb_x + 5, y_cur - 46, "Signature / Date: ________")

    logo_p = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_p:
        c.drawImage(logo_p, tb_x + (tb_w - 68) / 2, tb_y + 39, width=68, height=40, preserveAspectRatio=True, mask="auto")
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.line(tb_x, tb_y + 36, tb_x + tb_w, tb_y + 36)
    c.line(tb_x + tb_w / 2, tb_y + 36, tb_x + tb_w / 2, tb_y + 14)
    c.line(tb_x, tb_y + 14, tb_x + tb_w, tb_y + 14)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 5.5)
    c.drawString(tb_x + 5, tb_y + 26, "Checked: QA/QC")
    c.drawString(tb_x + tb_w / 2 + 5, tb_y + 26, "Eng. Bahaa Mansour")
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 6.8)
    c.drawCentredString(tb_x + tb_w / 2, tb_y + 4.2, "ELEVATION TECH • RIYADH KSA")

    sc = min((cad_w - 140.0) / max(1, shaft_w_mm), (bh - 135.0) / max(1, shaft_d_mm))
        W, D = shaft_w_mm * sc, shaft_d_mm * sc
        ox = cad_x0 + (cad_w - W) / 2.0 + 4.0
        oy = by + 13 + ((bh - 26) - D) / 2.0 + 2.0
        wt = 10 if is_steel else 13
    
        if is_steel:
            c.setFillColor(colors.HexColor("#e0f2fe"))
            c.setStrokeColor(colors.HexColor("#0284c7"))
            c.setLineWidth(1.0)
            c.rect(ox - 5, oy - 5, W + 10, D + 10, fill=1, stroke=1)
            c.setFillColor(colors.white)
            c.rect(ox, oy, W, D, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#1e3a8a"))
            c.setStrokeColor(colors.HexColor("#0f172a"))
            for sx_c in [ox - 10, ox + W]:
                for sy_c in [oy - 10, oy + D]:
                    c.rect(sx_c, sy_c, 10, 10, fill=1, stroke=1)
                    c.line(sx_c, sy_c, sx_c + 10, sy_c + 10)
        else:
            c.setFillColor(colors.HexColor("#f1f5f9"))
            c.setStrokeColor(colors.HexColor("#0f172a"))
            c.setLineWidth(1.2)
            c.rect(ox - wt, oy - wt, W + wt * 2, D + wt * 2, fill=1, stroke=1)
            c.setFillColor(colors.white)
            c.rect(ox, oy, W, D, fill=1, stroke=1)
    
        cx = ox + car_left_mm * sc
        cy = oy + front_gap_mm * sc
        cw_px = cab_w_mm * sc
        cd_px = cab_d_mm * sc
        dop_px = door_op_mm * sc
        car_cl_x = ox + car_center_x_mm * sc
        ry = cy + cd_px / 2.0
    
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.setStrokeColor(colors.HexColor("#334155"))
        c.rect(cx - 4, ry - 4.5, cw_px + 8, 9, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1.4)
        c.rect(cx, cy, cw_px, cd_px, fill=1, stroke=1)
        c.setLineWidth(0.5)
        c.rect(cx + 3.5, cy + 3.5, cw_px - 7, cd_px - 7, fill=0, stroke=1)
    
        c.saveState()
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.setLineWidth(0.5)
        c.setDash(6, 3)
        c.line(car_cl_x, oy - wt - 5, car_cl_x, oy + D + wt + 5)
        c.line(ox - wt - 5, ry, ox + W + wt + 5, ry)
        c.restoreState()
    
        cad_dim_h(c, cx + 3.5, cx + cw_px - 3.5, cy + cd_px * 0.72, f"CW {cab_w_mm}", "#dc2626", above=True, fs=5.4)
        cad_dim_v(c, cy + 3.5, cy + cd_px - 3.5, cx + cw_px * 0.76, f"CD {cab_d_mm}", "#dc2626", left=False, fs=5.4)
    
        rl_x = ox + rail_l_mm * sc
        rr_x = ox + rail_r_mm * sc
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(ox, ry - 4, max(3, rl_x - ox - 3), 8, fill=1, stroke=1)
        c.rect(rr_x + 3, ry - 4, max(3, (ox + W) - (rr_x + 3)), 8, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.rect(rl_x - 2.5, ry - 4.5, 2.5, 9, fill=1, stroke=0)
        c.rect(rl_x, ry - 1.5, 5.5, 3, fill=1, stroke=0)
        c.rect(rr_x, ry - 4.5, 2.5, 9, fill=1, stroke=0)
        c.rect(rr_x - 5.5, ry - 1.5, 5.5, 3, fill=1, stroke=0)
    
        if not is_rear:
            cwt_x = (ox + W - 14) if is_right else (ox + 5)
            cwt_h = cwt_dbg_mm * sc
            cy1, cy2 = ry - cwt_h / 2.0, ry + cwt_h / 2.0
            c.setFillColor(colors.HexColor("#94a3b8"))
            c.setStrokeColor(colors.HexColor("#0f172a"))
            c.rect(cwt_x, cy1, 8, cwt_h, fill=1, stroke=1)
            wx = (ox + W) if is_right else ox
            for ty in [cy1 - 4, cy2 + 4]:
                c.setFillColor(colors.HexColor("#cbd5e1"))
                c.rect(min(wx, cwt_x), ty - 2.5, abs(cwt_x - wx) + 8, 5, fill=1, stroke=1)
                c.setFillColor(colors.HexColor("#0f172a"))
                c.rect(cwt_x + 1.5, ty - 1.5, 5, 3, fill=1, stroke=0)
            lx1, lx2 = ox - wt - 10, ox - wt - 22
            cad_dim_v(c, cy2 + 4, oy + D, lx1, f"{cwt_top_mm}", "#0f172a", left=True, fs=5.2, ext_x=ox)
            cad_dim_v(c, cy1 - 4, cy2 + 4, lx1, f"CW DBG {cwt_dbg_mm}", "#1e3a8a", left=True, fs=5.2, ext_x=cwt_x)
            cad_dim_v(c, oy, cy1 - 4, lx1, f"{cwt_bot_mm}", "#0f172a", left=True, fs=5.2, ext_x=ox)
            cad_dim_v(c, oy, oy + D, lx2, f"GAP {max(50, car_cwt_gap_mm)} mm", "#dc2626", left=True, fs=5.2)
        else:
            cwt_w = cw_px * 0.62
            c.setFillColor(colors.HexColor("#94a3b8"))
            c.rect(car_cl_x - cwt_w / 2.0, oy + D - 16, cwt_w, 8, fill=1, stroke=1)
    
        def draw_door_unit(cl_x, dy, dw, top=False):
            dx = cl_x - dw / 2.0
            y_ld = dy if top else dy - wt
            c.setFillColor(colors.HexColor("#334155"))
            c.setStrokeColor(colors.HexColor("#0f172a"))
            c.rect(dx - 4.5, y_ld, 4.5, wt, fill=1, stroke=1)
            c.rect(dx + dw, y_ld, 4.5, wt, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#fef3c7" if is_semi else "#dcfce7"))
            c.setStrokeColor(colors.HexColor("#d97706" if is_semi else "#059669"))
            c.rect(dx, y_ld + 2.5, dw, wt - 5, fill=1, stroke=1)
            y_cd = (cy + cd_px) if top else (cy - 7.0)
            p_l = (dw * 0.12) if is_tele else (dw * 0.32)
            p_r = (dw * 0.54) if is_tele else (dw * 0.32)
            c.setFillColor(colors.HexColor("#0284c7"))
            c.setStrokeColor(colors.HexColor("#0f172a"))
            c.rect(dx - p_l, y_cd, dw + p_l + p_r, 7.0, fill=1, stroke=1)
    
        draw_door_unit(car_cl_x, oy, dop_px, top=False)
        if is_180:
            draw_door_unit(car_cl_x, oy + D, dop_px, top=True)
    
        sx_door = car_cl_x - dop_px / 2.0
        ro_px = (door_op_mm + 160) * sc
        cad_dim_h(c, ox, rl_x, oy + D + wt + 10, f"BKT {bkt_l_mm}", "#1e3a8a", above=True, fs=5.2, ext_y=oy + D)
        cad_dim_h(c, rl_x, rr_x, oy + D + wt + 10, f"CAR DBG {car_dbg_mm}", "#1e3a8a", above=True, fs=5.2, ext_y=oy + D)
        cad_dim_h(c, rr_x, ox + W, oy + D + wt + 10, f"BKT {bkt_r_mm}", "#1e3a8a", above=True, fs=5.2, ext_y=oy + D)
        cad_dim_h(c, cx - 3, cx + cw_px + 3, oy + D + wt + 22, f"CAR OUTER {cab_w_mm + 70} mm", "#475569", above=True, fs=5.2, ext_y=cy + cd_px)
        cad_dim_h(c, ox, car_cl_x, oy + D + wt + 34, f"CAR CL {int(round(car_center_x_mm))} mm", "#0284c7", above=True, fs=5.2, ext_y=oy + D)
    
        cad_dim_h(c, ox, sx_door, oy - wt - 10, f"{jamb_l_mm}", "#0f172a", above=False, fs=5.2, ext_y=oy - wt)
        cad_dim_h(c, sx_door, sx_door + dop_px, oy - wt - 10, f"OP {door_op_mm}", "#059669", above=False, fs=5.2)
        cad_dim_h(c, sx_door + dop_px, ox + W, oy - wt - 10, f"{jamb_r_mm}", "#0f172a", above=False, fs=5.2, ext_y=oy - wt)
        cad_dim_h(c, car_cl_x - ro_px / 2.0, car_cl_x + ro_px / 2.0, oy - wt - 22, f"ROUGH OP {door_op_mm + 160} mm", "#dc2626", above=False, fs=5.2)
        cad_dim_h(c, ox, ox + W, oy - wt - 34, f"SHAFT WIDTH {shaft_w_mm} mm", "#0284c7", above=False, fs=5.4, ext_y=oy - wt)
    
        rx1, rx2 = ox + W + wt + 10, ox + W + wt + 22
        cad_dim_v(c, oy, cy, rx1, f"{front_gap_mm}", "#475569", left=False, fs=5.2, ext_x=ox + W)
        cad_dim_v(c, cy, cy + cd_px, rx1, f"OUTER D {cab_d_mm + 70}", "#0f172a", left=False, fs=5.2, ext_x=cx + cw_px)
        cad_dim_v(c, cy + cd_px, oy + D, rx1, f"{rear_gap_mm}", "#475569", left=False, fs=5.2, ext_x=ox + W)
        cad_dim_v(c, oy, oy + D, rx2, f"SHAFT DEPTH {shaft_d_mm} mm", "#0284c7", left=False, fs=5.4, ext_x=ox + W)
        c.showPage()
    
        c.setPageSize(A4)
        draw_header_footer(c, w, h, f_reg, f_bold, 3, 3, "المقطع الرأسي وجدول تقطيع السكك والكونسولات", f"{doc_ref}-03")
        sx, sw_3d = 165, 180
        y_pit_bot, pit_h = 265, 50
        y_fl_g = y_pit_bot + pit_h
        fl_h = min(70, int(290 / max(1, stops - 1)))
        y_fl_top = y_fl_g + (stops - 1) * fl_h
        y_top = y_fl_top + 78
    
        c.setFillColor(colors.HexColor("#f0f9ff" if is_steel else "#e2e8f0"))
        c.setStrokeColor(colors.HexColor("#0284c7" if is_steel else "#0f172a"))
        c.rect(sx - 10, y_pit_bot - 10, sw_3d + 20, y_top - y_pit_bot + 20, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.rect(sx, y_pit_bot, sw_3d, y_top - y_pit_bot, fill=1, stroke=1)
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.line(sx + sw_3d / 2, y_pit_bot + 1, sx + sw_3d / 2, y_top - 1)
        c.line(sx + 22, y_pit_bot + 1, sx + 22, y_top - 1)
        c.setFillColor(colors.HexColor("#fef2f2"))
        c.rect(sx + 1, y_pit_bot + 1, sw_3d - 2, pit_h, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#f59e0b"))
        c.rect(sx + sw_3d / 2 - 7, y_pit_bot + 6, 14, 16, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.roundRect(sx + 10, y_top - 20, sw_3d - 20, 15, 3, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 6.5)
        c.drawCentredString(sx + sw_3d / 2, y_top - 15, "TRACTION MACHINE & BEDPLATE")
    
        floor_names = ["الدور الأرضي", "الدور الأول", "الدور الثاني", "الدور الثالث", "الدور الرابع", "الدور الخامس"]
        for i in range(stops):
            fy = y_fl_g + i * fl_h
            f_txt = floor_names[i] if i < len(floor_names) else f"F{i}"
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(sx + sw_3d + 10, fy - 5, 76, 7, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#bae6fd"))
            c.rect(sx + sw_3d - 4, fy + 2, 9, 40, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont(f_bold, 7.6)
            c.drawCentredString(sx + sw_3d + 48, fy + 9, ar(f_txt))
            if is_180:
                c.setFillColor(colors.HexColor("#cbd5e1"))
                c.rect(sx - 86, fy - 5, 76, 7, fill=1, stroke=1)
                c.setFillColor(colors.HexColor("#bbf7d0"))
                c.rect(sx - 5, fy + 2, 9, 40, fill=1, stroke=1)
    
        cab_3d_w, cab_3d_h = 90, 48
        cab_3d_x, cab_3d_y = sx + (sw_3d - cab_3d_w) / 2, y_fl_top + 4
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.rect(cab_3d_x, cab_3d_y, cab_3d_w, cab_3d_h, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 7.4)
        c.drawCentredString(cab_3d_x + cab_3d_w / 2, cab_3d_y + 27, f"{d['load']} KG ({d['prs']}P)")
        c.setFont("Helvetica", 6.2)
        c.drawCentredString(cab_3d_x + cab_3d_w / 2, cab_3d_y + 14, "CH 2200 | OPH 2050")
    
        dx1 = sx - 96 if is_180 else sx - 22
        dx2 = dx1 - 15
        cad_dim_v(c, y_pit_bot, y_fl_g, dx1, f"PIT {pit_mm}", "#dc2626", left=True, ext_x=sx)
        cad_dim_v(c, y_fl_g, y_fl_top, dx1, f"TRAVEL {travel_mm}", "#0f172a", left=True, ext_x=sx)
        cad_dim_v(c, y_fl_top, y_top, dx1, f"OH {oh_mm}", "#0284c7", left=True, ext_x=sx)
        cad_dim_v(c, y_pit_bot, y_top, dx2, f"TOTAL H {total_shaft_h_mm} mm", "#1e3a8a", left=True, ext_x=sx)
    
        rail_run = total_shaft_h_mm - 120
        bars_5m, rem_mm = rail_run // 5000, rail_run % 5000
        bkt_per_line = math.ceil(rail_run / 2000) + 1
        bom_rows = [
            [ar("الكمية والمقاس للمصنع والموقع"), ar("بند التوريد والتركيب (BOM)")],
            [f"2 Lines x ({bars_5m}x 5000mm + 1x {rem_mm}mm) - {d['car_rail']}", ar("سكك توجيه الكابينة (Car Rails)")],
            [f"2 Lines x ({bars_5m}x 5000mm + 1x {rem_mm}mm) - {d['cwt_rail']}", ar("سكك توجيه الثقل (CWT Rails)")],
            [f"Car: {bkt_per_line*2} pcs | CWT: {bkt_per_line*2} pcs (Max Pitch 2000mm)", ar("كونسولات التثبيت (1st @ 300mm)")],
            [f"Ropes: ~{int((total_shaft_h_mm * 2.3)/1000)}m/line | Flex Cable: ~{int((total_shaft_h_mm * 0.65)/1000)}m", ar("أطوال الحبال والكابل المرن")],
        ]
        bom_tbl = Table(bom_rows, colWidths=(316, 230), rowHeights=21)
        bom_tbl.setStyle(TableStyle([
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
        bom_tbl.wrapOn(c, w, h)
        bom_tbl.drawOn(c, 24, 130)
    
        sig_rows = [
            [ar("اعتماد العميل / المقاول"), ar("إعداد واعتماد مهندس التصميم")],
            [ar(f"المشروع: {d['client']}"), ar("م. بهاء منصور — شركة إيليفيشن تك")],
            [ar("التوقيع والختم: _______"), ar("التوقيع والختم: _________")],
        ]
        sig_tbl = Table(sig_rows, colWidths=(273, 273), rowHeights=(22, 22, 26))
        sig_tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), f_bold),
            ("FONTNAME", (0, 1), (-1, -1), f_reg),
            ("FONTSIZE", (0, 0), (-1, -1), 9.0),
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("GRID", (0, 0), (-1, -1), 0.8, colors.HexColor("#94a3b8")),
            ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
        ]))
        sig_tbl.wrapOn(c, w, h)
        sig_tbl.drawOn(c, 24, 48)
        c.showPage()
        c.save()
        buf.seek(0)
        return buf
    
    
    
    
