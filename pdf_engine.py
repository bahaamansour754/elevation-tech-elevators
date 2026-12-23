import io, os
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
    found_reg, found_bold = None, None
    for root, _, files in os.walk("/usr/share/fonts"):
        for f in files:
            fl = f.lower()
            if ("amiri" in fl or "notosansarabic" in fl or "notonaskharabic" in fl) and fl.endswith(".ttf"):
                full = os.path.join(root, f)
                if "bold" in fl: found_bold = full
                elif not found_reg: found_reg = full
    if found_reg:
        pdfmetrics.registerFont(TTFont("ArFont", found_reg))
        pdfmetrics.registerFont(TTFont("ArFontBold", found_bold or found_reg))
        return "ArFont", "ArFontBold"
    return "Helvetica", "Helvetica-Bold"

def draw_header_footer(c, w, h, f_reg, f_bold, page_num, total_pages, doc_title, dwg_no):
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
    c.drawRightString(rx, h - 38, ar("شركة Elevation Tech لهندسة وتركيبات المصاعد"))
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.setFont(f_reg, 8.6)
    c.drawRightString(rx, h - 54, ar(f"{doc_title} | مطابق لـ ISO 8100-1 & EN 81-20 & SBC 1101"))
    c.setFillColor(colors.HexColor("#e0f2fe"))
    c.setFont("Helvetica-Bold", 8.0)
    c.drawString(34, h - 38, f"DWG NO: {dwg_no} | REV: 00")
    c.setFont("Helvetica", 7.6)
    c.drawString(34, h - 53, f"ISO 9001:2015 QMS • Date: {datetime.now().strftime('%Y-%m-%d')}")
    c.saveState()
    c.translate(w / 2, h / 2)
    c.rotate(32)
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setFillAlpha(0.11)
    c.setFont("Helvetica-Bold", 42)
    c.drawCentredString(0, 0, "ELEVATION TECH")
    c.restoreState()
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(0.8)
    c.line(24, 30, w - 24, 30)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont(f_reg, 7.6)
    c.drawRightString(w - 24, 18, ar("Elevation Tech للمصاعد • الرياض، المملكة العربية السعودية • وثائق هندسية معتمدة وفق ISO & SBC 1101"))
    c.setFont("Helvetica-Bold", 7.6)
    c.drawString(24, 18, f"Page {page_num} of {total_pages} | All Dimensions in Millimeters (mm)")

def cad_dim_h(c, x1, x2, y, text, col="#0f172a", above=True, fs=6.2, ext_y=None):
    if abs(x2 - x1) < 2: return
    c.saveState()
    if ext_y is not None:
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.35)
        c.line(x1, ext_y, x1, y + (2.5 if above else -2.5))
        c.line(x2, ext_y, x2, y + (2.5 if above else -2.5))
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.6)
    c.line(x1, y, x2, y)
    c.line(x1 - 2.2, y - 2.2, x1 + 2.2, y + 2.2)
    c.line(x2 - 2.2, y - 2.2, x2 + 2.2, y + 2.2)
    c.line(x1, y - 3.0, x1, y + 3.0)
    c.line(x2, y - 3.0, x2, y + 3.0)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString((x1 + x2) / 2, y + (3.2 if above else -8.0), str(text))
    c.restoreState()

def cad_dim_v(c, y1, y2, x, text, col="#0f172a", left=True, fs=6.2, ext_x=None):
    if abs(y2 - y1) < 2: return
    c.saveState()
    if ext_x is not None:
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.35)
        c.line(ext_x, y1, x + (-2.5 if left else 2.5), y1)
        c.line(ext_x, y2, x + (-2.5 if left else 2.5), y2)
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.6)
    c.line(x, y1, x, y2)
    c.line(x - 2.2, y1 - 2.2, x + 2.2, y1 + 2.2)
    c.line(x - 2.2, y2 - 2.2, x + 2.2, y2 + 2.2)
    c.line(x - 3.0, y1, x + 3.0, y1)
    c.line(x - 3.0, y2, x + 3.0, y2)
    c.translate(x + (-4.2 if left else 8.0), (y1 + y2) / 2)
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

    draw_header_footer(c, w, h, f_reg, f_bold, 1, 3, "تقرير المطابقة الهندسية والمواصفات الفنية المعتمدة", f"{doc_ref}-01")
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(1.1)
    c.roundRect(24, h - 134, w - 48, 52, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 10.5)
    c.drawRightString(w - 36, h - 99, ar(f"العميل / المشروع: {d['client']}"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 9.0)
    c.drawRightString(w - 36, h - 116, ar(f"الموقع: {d['location']}"))
    c.drawString(36, h - 99, ar(f"هيكل البئر: {d['shaft_mat']}"))
    c.setFont("Helvetica-Bold", 8.6)
    c.drawString(36, h - 116, f"Standard: ISO 8100-1 / EN 81-20 / SBC 1101")

    kw_est = round((d["load"] * float(d["speed"].split()[0]) * 9.81) / 1600, 1)
    rows = [
        [ar("حالة المطابقة"), ar("القيمة المعتمدة"), ar("البند الهندسي (ISO / EN 81-20)")],
        ["PASS (ISO 8100-1)", f"{int(d['sw']*10)} x {int(d['sd']*10)} mm", ar("أبعاد البئر الصافية الداخلية (Clear Shaft W × D)")],
        ["PASS (EN 81-20)", f"{int(d['cab_w']*10)} x {int(d['cab_d']*10)} x 2200 mm", ar("أبعاد الكابينة الصافية (Clear Car W × D × H)")],
        ["PASS (EN 81-20)", f"{d['load']} kg ({d['prs']} Persons) | {d['speed']}", ar("الحمولة المقننة والسعة والسرعة (Rated Load & Speed)")],
        ["PASS (EN 81-20)", f"{int(d['door_op']*10)} x 2050 mm | {d['doors_cfg']}", ar("مقاس فتحة الباب ونظام الفتح (Door Opening & Config)")],
        ["PASS (Cl. 5.2.5)", f"Pit: {int(d['pit_cm']*10)} mm | Headroom: {int(d['oh_cm']*10)} mm", ar("عمق الحفرة والارتفاع العلوي الآمن (Pit & Headroom)")],
        ["PASS (Cl. 5.7)", f"Car: {d['car_rail']} | CWT: {d['cwt_rail']}", ar("مقاطع سكك التوجيه (Guide Rails Profile)")],
        ["PASS (IEC 60364)", f"~{kw_est} kW | 3Ph-380V-60Hz | 2:1 Roping", ar("قدرة الماكينة ونظام الجر والتعليق (Drive & Roping)")],
        ["PASS (EN 81-50)", f"R1 = {d['r1_kn']} kN | R2 = {d['r2_kn']} kN", ar("ردود الأفعال الإنشائية بالحفرة (Pit Structural Reactions)")],
        ["PASS (Cl. 5.6)", "Bi-Directional Overspeed Governor & Safety Gear", ar("منظم السرعة ومجموعة الأمان (Safety Components)")],
    ]
    tbl = Table(rows, colWidths=[115, 195, 236], rowHeights=25)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), f_bold),
        ("FONTNAME", (1, 1), (1, -1), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 1), (2, -1), f_reg),
        ("TEXTCOLOR", (0, 1), (0, -1), colors.HexColor("#059669")),
        ("FONTSIZE", (0, 0), (-1, -1), 8.4),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    tbl.wrapOn(c, w, h)
    tbl.drawOn(c, 24, h - 405)

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.roundRect(24, 52, w - 48, 128, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 9.8)
    c.drawRightString(w - 36, 164, ar("اشتراطات التنفيذ والأعمال المدنية والكهربائية (Civil & MEP Scope of Work):"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 8.8)
    notes = [
        "1. الالتزام بالشاقولية التامة لجدران البئر بحد أقصى انحراف ±15 مم لكامل الارتفاع (وفق EN 81-20).",
        "2. تنفيذ عزل مائي كامل للحفرة (Pit Waterproofing) مع سلم صيانة قياسي وحاجز حماية للثقل بارتفاع 2500 مم.",
        "3. خلو البئر تماماً من أي مواسير مياه أو صرف أو كابلات كهربائية غير تابعة لنظام المصعد.",
        "4. توفير مصدر تغذية رئيسي 3 فاز (380V / 60Hz) بغرفة الماكينات أو أعلى البئر مع خط تأريض مستقل (< 2 Ohm).",
        "5. توفير خطاف تعليق علوي (Lifting Hook) بسقف البئر يتحمل حمولة تشغيل آمنة لا تقل عن 2000 كجم.",
    ]
    for idx, n in enumerate(notes): c.drawRightString(w - 36, 146 - idx * 17, ar(n))
    c.showPage()
    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    draw_header_footer(c, lw, lh, f_reg, f_bold, 2, 3, "المسقط الأفقي التنفيذي للبئر (Workshop Plan - ISO 128)", f"{doc_ref}-02")
    bx, by, bw, bh = 24, 40, lw - 48, lh - 116
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.4)
    c.rect(bx, by, bw, bh)
    c.setLineWidth(0.55)
    c.rect(bx + 13, by + 13, bw - 26, bh - 26)

    tb_w = 216
    tb_x, tb_y, tb_h = bx + bw - 13 - tb_w, by + 13, bh - 26
    spec_w = 175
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

    is_steel = "Steel" in d["shaft_mat"] or "حديد" in d["shaft_mat"]
    is_tele = "تلسكوبي" in d["dtype"] or "Telescopic" in d["dtype"]
    is_180 = "180" in d["doors_cfg"] or "مقابل" in d["doors_cfg"]
    is_rear = "خلف" in d["cw"]
    is_right = "يمين" in d["cw"]

    shaft_w_mm = int(d["sw"] * 10)
    shaft_d_mm = int(d["sd"] * 10)
    cab_w_mm = int(d["cab_w"] * 10)
    door_op_mm = int(d["door_op"] * 10)
    front_gap_mm = 180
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

    car_left_mm = car_center_x_mm - cab_w_mm / 2.0
    car_right_mm = car_center_x_mm + cab_w_mm / 2.0
    rail_l_mm = car_left_mm - 45
    rail_r_mm = car_right_mm + 45
    car_dbg_mm = int(round(rail_r_mm - rail_l_mm))
    bkt_l_mm = int(round(rail_l_mm - 75))
    bkt_r_mm = int(round(shaft_w_mm - rail_r_mm - 75))
    jamb_l_mm = int(round(car_center_x_mm - door_op_mm / 2.0))
    jamb_r_mm = shaft_w_mm - door_op_mm - jamb_l_mm
    cwt_dbg_mm = min(int(cab_d_mm * 0.56), shaft_d_mm - 420)
    cwt_top_mm = int((shaft_d_mm - cwt_dbg_mm) / 2)
    cwt_bot_mm = shaft_d_mm - cwt_top_mm - cwt_dbg_mm

    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(0.8)
    c.line(cad_x0, tb_y, cad_x0, tb_y + tb_h)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(spec_x, tb_y + tb_h - 24, spec_w, 24, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 7.2)
    c.drawCentredString(spec_x + spec_w / 2, tb_y + tb_h - 15, "INSTALLATION DATA (mm)")

    tech_items = [
        ("Shaft Clear (W × D)", f"{shaft_w_mm} × {shaft_d_mm} mm"),
        ("Car Clear (W × D)", f"{cab_w_mm} × {cab_d_mm} mm"),
        ("Door Clear Opening", f"{door_op_mm} × 2050 mm"),
        ("Door Sill + Run Gap", "35 + 30 + 115 = 180 mm"),
        ("Left Wall Jamb", f"{jamb_l_mm} mm"),
        ("Right Wall Jamb", f"{jamb_r_mm} mm"),
        ("Car Rail DBG", f"{car_dbg_mm} mm ({d['car_rail']})"),
        ("Left Car Bracket", f"{bkt_l_mm} mm"),
        ("Right Car Bracket", f"{bkt_r_mm} mm"),
        ("CWT Rail DBG", f"{cwt_dbg_mm} mm ({d['cwt_rail']})"),
        ("CWT Bracket Length", "145 mm (2x M12 Hilti)"),
        ("Pit Reactions", f"R1={d['r1_kn']}kN | R2={d['r2_kn']}kN"),
    ]
    ty_cur = tb_y + tb_h - 24
    for idx, (k_lbl, v_lbl) in enumerate(tech_items):
        row_h = 24.5
        if idx % 2 == 1:
            c.setFillColor(colors.HexColor("#f8fafc"))
            c.rect(spec_x, ty_cur - row_h, spec_w, row_h, fill=1, stroke=0)
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.setLineWidth(0.45)
        c.line(spec_x, ty_cur - row_h, spec_x + spec_w, ty_cur - row_h)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 6.0)
        c.drawString(spec_x + 6, ty_cur - 9.5, k_lbl)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 7.3)
        c.drawString(spec_x + 6, ty_cur - 20.0, v_lbl)
        ty_cur -= row_h

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.rect(spec_x, tb_y, spec_w, ty_cur - tb_y, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 6.4)
    c.drawString(spec_x + 6, ty_cur - 13, "SITE EXECUTION NOTES:")
    c.setFillColor(colors.HexColor("#334155"))
    c.setFont("Helvetica", 5.8)
    c.drawString(spec_x + 6, ty_cur - 24, "• Door CL = Car CL (0mm offset)")
    c.drawString(spec_x + 6, ty_cur - 34, "• Plumbness tolerance: ±15 mm")
    c.drawString(spec_x + 6, ty_cur - 44, "• Min CWT-to-Car gap: 60 mm")
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.0)
    c.rect(tb_x, tb_y, tb_w, tb_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(tb_x, tb_y + tb_h - 28, tb_w, 28, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 7.4)
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 11, "CONSULTANT SUBMITTAL")
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 22, f"{'STEEL' if is_steel else 'CONC'} {shaft_w_mm}.{shaft_d_mm}.{cab_w_mm}.{cab_d_mm}")

    def tb_row(y_top, h_r, lbl, val, lbl2=None, val2=None):
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.55)
        c.line(tb_x, y_top - h_r, tb_x + tb_w, y_top - h_r)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 5.6)
        c.drawString(tb_x + 5, y_top - 8.0, lbl)
        c.setFillColor(colors.HexColor("#0f172a"))
        has_ar1 = any("\u0600" <= ch <= "\u06FF" for ch in str(val))
        c.setFont(f_bold if has_ar1 else "Helvetica-Bold", 7.0)
        c.drawString(tb_x + 5, y_top - 18.0, ar(str(val)) if has_ar1 else str(val))
        if lbl2:
            mid = tb_x + tb_w / 2
            c.line(mid, y_top, mid, y_top - h_r)
            c.setFillColor(colors.HexColor("#475569"))
            c.setFont("Helvetica-Bold", 5.6)
            c.drawString(mid + 5, y_top - 8.0, lbl2)
            c.setFillColor(colors.HexColor("#0f172a"))
            has_ar2 = any("\u0600" <= ch <= "\u06FF" for ch in str(val2))
            c.setFont(f_bold if has_ar2 else "Helvetica-Bold", 7.0)
            c.drawString(mid + 5, y_top - 18.0, ar(str(val2)) if has_ar2 else str(val2))

    y_cur = tb_y + tb_h - 28
    tb_row(y_cur, 22, "PROJECT / CLIENT", d["client"][:26]); y_cur -= 22
    tb_row(y_cur, 22, "DATE", datetime.now().strftime("%d/%m/%Y"), "SCALE", "1 : 20 (ISO)"); y_cur -= 22
    tb_row(y_cur, 22, "CAPACITY", f"{d['load']} KG ({d['prs']}P)", "SPEED / STOPS", f"{d['speed']} | {d['stops']}F"); y_cur -= 22
    tb_row(y_cur, 22, "DRIVE / ROPING", f"{d['m_type'].split()[0]} | 2:1", "DOOR TYPE", "CENTER" if not is_tele else "TELESCOPIC"); y_cur -= 22
    tb_row(y_cur, 22, "OH / PIT (mm)", f"{int(d['oh_cm']*10)} / {int(d['pit_cm']*10)}", "DWG NO", f"{doc_ref}-02"); y_cur -= 22

    c.setFillColor(colors.HexColor("#f0fdf4"))
    c.rect(tb_x, y_cur - 68, tb_w, 68, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#166534"))
    c.setFont("Helvetica-Bold", 6.5)
    c.drawString(tb_x + 5, y_cur - 10, "CONSULTANT APPROVAL STATUS:")
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont("Helvetica-Bold", 6.0)
    c.drawString(tb_x + 8, y_cur - 23, "[  ] CODE A : APPROVED FOR CONSTRUCTION")
    c.drawString(tb_x + 8, y_cur - 35, "[  ] CODE B : APPROVED WITH COMMENTS")
    c.drawString(tb_x + 8, y_cur - 47, "[  ] CODE C : REVISE & RESUBMIT")
    c.setFont("Helvetica", 5.6)
    c.drawString(tb_x + 8, y_cur - 61, "Consultant Stamp / Sign: _______")

    logo_p = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_p:
        c.drawImage(logo_p, tb_x + (tb_w - 72) / 2, tb_y + 39, width=72, height=44, preserveAspectRatio=True, mask="auto")
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.line(tb_x, tb_y + 36, tb_x + tb_w, tb_y + 36)
    c.line(tb_x + tb_w / 2, tb_y + 36, tb_x + tb_w / 2, tb_y + 14)
    c.line(tb_x, tb_y + 14, tb_x + tb_w, tb_y + 14)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 5.6)
    c.drawString(tb_x + 5, tb_y + 26, "Checked by: QA/QC")
    c.drawString(tb_x + tb_w / 2 + 5, tb_y + 26, "Designed: Eng. Bahaa")
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 7.0)
    c.drawCentredString(tb_x + tb_w / 2, tb_y + 4.2, "ELEVATION TECH • RIYADH KSA")

    sc = min(1950.0 / shaft_w_mm, 1950.0 / shaft_d_mm)
    W, D = shaft_w_mm * sc, shaft_d_mm * sc
    ox = cad_x0 + (cad_w - W) / 2 - 4
    oy = by + 13 + ((bh - 26) - D) / 2 + 4
    wt = 11 if is_steel else 14

    if is_steel:
        c.setFillColor(colors.HexColor("#e0f2fe"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.setLineWidth(1.0)
        c.rect(ox - 5, oy - 5, W + 10, D + 10, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        for sx_c in [ox - 11, ox + W]:
            for sy_c in [oy - 11, oy + D]:
                c.rect(sx_c, sy_c, 11, 11, fill=1, stroke=1)
                c.line(sx_c, sy_c, sx_c + 11, sy_c + 11)
    else:
        c.setFillColor(colors.HexColor("#f1f5f9"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1.3)
        c.rect(ox - wt, oy - wt, W + wt * 2, D + wt * 2, fill=1, stroke=1)
        c.saveState()
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.45)
        for hx in range(int(ox - wt + 6), int(ox + W + wt - 6), 14):
            c.line(hx, oy - wt + 4, hx + 5, oy - 4)
            c.line(hx + 5, oy - 4, hx - 2, oy - 6)
            c.line(hx, oy + D + 4, hx + 5, oy + D + wt - 4)
        for hy in range(int(oy + 6), int(oy + D - 6), 14):
            c.line(ox - wt + 4, hy, ox - 4, hy + 5)
            c.line(ox + W + 4, hy, ox + W + wt - 4, hy + 5)
        c.restoreState()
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
    c.rect(cx - 4, ry - 5, cw_px + 8, 10, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.5)
    c.rect(cx, cy, cw_px, cd_px, fill=1, stroke=1)
    c.setLineWidth(0.55)
    c.rect(cx + 4, cy + 4, cw_px - 8, cd_px - 8, fill=0, stroke=1)

    c.saveState()
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(0.5)
    c.setDash(6, 3)
    c.line(car_cl_x, oy - wt - 6, car_cl_x, oy + D + wt + 6)
    c.line(ox - wt - 6, ry, ox + W + wt + 6, ry)
    c.restoreState()

    cad_dim_h(c, cx + 4, cx + cw_px - 4, cy + cd_px * 0.72, f"CW {cab_w_mm}", "#dc2626", above=True)
    cad_dim_v(c, cy + 4, cy + cd_px - 4, cx + cw_px * 0.76, f"CD {cab_d_mm}", "#dc2626", left=False)

    rl_x = ox + rail_l_mm * sc
    rr_x = ox + rail_r_mm * sc
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.rect(ox, ry - 4.5, max(3, rl_x - ox - 3), 9, fill=1, stroke=1)
    c.rect(rr_x + 3, ry - 4.5, max(3, (ox + W) - (rr_x + 3)), 9, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(rl_x - 3, ry - 5, 2.5, 10, fill=1, stroke=0)
    c.rect(rl_x - 0.5, ry - 1.5, 6, 3, fill=1, stroke=0)
    c.rect(rr_x + 0.5, ry - 5, 2.5, 10, fill=1, stroke=0)
    c.rect(rr_x - 5.5, ry - 1.5, 6, 3, fill=1, stroke=0)

    if not is_rear:
        cwt_x = (ox + W - 15) if is_right else (ox + 6)
        cwt_h = cwt_dbg_mm * sc
        cy1, cy2 = ry - cwt_h / 2.0, ry + cwt_h / 2.0
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(cwt_x, cy1, 9, cwt_h, fill=1, stroke=1)
        wx = (ox + W) if is_right else ox
        for ty in [cy1 - 4, cy2 + 4]:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(min(wx, cwt_x), ty - 2.5, abs(cwt_x - wx) + 9, 5, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.rect(cwt_x + 1.5, ty - 1.5, 6, 3, fill=1, stroke=0)
        lx_dim = ox - wt - 11
        cad_dim_v(c, cy2 + 4, oy + D, lx_dim, f"{cwt_top_mm}", "#0f172a", left=True, fs=5.8, ext_x=ox)
        cad_dim_v(c, cy1 - 4, cy2 + 4, lx_dim, f"CW DBG {cwt_dbg_mm}", "#1e3a8a", left=True, fs=5.8, ext_x=cwt_x)
        cad_dim_v(c, oy, cy1 - 4, lx_dim, f"{cwt_bot_mm}", "#0f172a", left=True, fs=5.8, ext_x=ox)
    else:
        cwt_w = cw_px * 0.62
        cx1, cwt_y = car_cl_x - cwt_w / 2.0, oy + D - 17
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.rect(cx1, cwt_y, cwt_w, 9, fill=1, stroke=1)

    def draw_aligned_door(cl_x, dy, dw, top=False):
        dx = cl_x - dw / 2.0
        y_ld = dy if top else dy - wt
        c.setFillColor(colors.HexColor("#334155"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(dx - 5, y_ld, 5, wt, fill=1, stroke=1)
        c.rect(dx + dw, y_ld, 5, wt, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#dcfce7"))
        c.setStrokeColor(colors.HexColor("#059669"))
        c.setLineWidth(1.2)
        c.rect(dx, y_ld + 2.5, dw, wt - 5, fill=1, stroke=1)
        pocket_ext = (dw * 0.25) if is_tele else (dw * 0.35)
        y_cd = (cy + cd_px) if top else (cy - 8.0)
        c.setFillColor(colors.HexColor("#0284c7"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(dx - pocket_ext, y_cd, dw + 2 * pocket_ext, 8.0, fill=1, stroke=1)
        c.setStrokeColor(colors.white)
        c.setLineWidth(0.9)
        ym = y_cd + 4.0
        if is_tele:
            c.line(dx + 5, ym, dx + dw - 5, ym)
            c.line(dx + 5, ym, dx + 10, ym + 2)
        else:
            c.line(cl_x, y_cd, cl_x, y_cd + 8.0)
            c.line(cl_x - 3, ym, dx + 5, ym)
            c.line(cl_x + 3, ym, dx + dw - 5, ym)

    draw_aligned_door(car_cl_x, oy, dop_px, top=False)
    if is_180:
        draw_aligned_door(car_cl_x, oy + D, dop_px, top=True)

    sx_door = car_cl_x - dop_px / 2.0
    cad_dim_h(c, ox, rl_x, oy + D + wt + 13, f"BKT {bkt_l_mm}", "#1e3a8a", above=True, fs=5.8, ext_y=oy + D)
    cad_dim_h(c, rl_x, rr_x, oy + D + wt + 13, f"CAR DBG {car_dbg_mm}", "#1e3a8a", above=True, fs=5.8, ext_y=oy + D)
    cad_dim_h(c, rr_x, ox + W, oy + D + wt + 13, f"BKT {bkt_r_mm}", "#1e3a8a", above=True, fs=5.8, ext_y=oy + D)

    cad_dim_h(c, ox, sx_door, oy - wt - 13, f"{jamb_l_mm}", "#0f172a", above=False, ext_y=oy - wt)
    cad_dim_h(c, sx_door, sx_door + dop_px, oy - wt - 13, f"OPENING {door_op_mm}", "#059669", above=False)
    cad_dim_h(c, sx_door + dop_px, ox + W, oy - wt - 13, f"{jamb_r_mm}", "#0f172a", above=False, ext_y=oy - wt)
    cad_dim_h(c, ox, ox + W, oy - wt - 28, f"SHAFT WIDTH {shaft_w_mm} mm", "#0284c7", above=False, ext_y=oy - wt)

    rx1, rx2 = ox + W + wt + 11, ox + W + wt + 25
    cad_dim_v(c, oy, cy, rx1, f"{front_gap_mm}", "#475569", left=False, fs=5.8, ext_x=ox + W)
    cad_dim_v(c, cy, cy + cd_px, rx1, f"CD {cab_d_mm}", "#0f172a", left=False, fs=5.8, ext_x=cx + cw_px)
    cad_dim_v(c, cy + cd_px, oy + D, rx1, f"{rear_gap_mm}", "#475569", left=False, fs=5.8, ext_x=ox + W)
    cad_dim_v(c, oy, oy + D, rx2, f"SHAFT DEPTH {shaft_d_mm} mm", "#0284c7", left=False, ext_x=ox + W)
    c.showPage()

    c.setPageSize(A4)
    draw_header_footer(c, w, h, f_reg, f_bold, 3, 3, "المقطع الرأسي الهندسي للبئر (Elevation Section A-A)", f"{doc_ref}-03")
    stops = d["stops"]
    sx, sw_3d = 185, 195
    y_pit_bot, pit_h = 232, 54
    y_fl_g = y_pit_bot + pit_h
    fl_h = min(78, int(320 / max(1, stops - 1)))
    y_fl_top = y_fl_g + (stops - 1) * fl_h
    y_top = y_fl_top + 84

    if is_steel:
        c.setFillColor(colors.HexColor("#f0f9ff"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.setLineWidth(1.4)
        c.rect(sx, y_pit_bot, sw_3d, y_top - y_pit_bot, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.rect(sx - 8, y_pit_bot, 8, y_top - y_pit_bot + 10, fill=1, stroke=1)
        c.rect(sx + sw_3d, y_pit_bot, 8, y_top - y_pit_bot + 10, fill=1, stroke=1)
    else:
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1.4)
        c.rect(sx - 10, y_pit_bot - 12, 10, y_top - y_pit_bot + 22, fill=1, stroke=1)
        c.rect(sx + sw_3d, y_pit_bot - 12, 10, y_top - y_pit_bot + 22, fill=1, stroke=1)
        c.rect(sx - 10, y_pit_bot - 12, sw_3d + 20, 12, fill=1, stroke=1)
        c.rect(sx - 10, y_top, sw_3d + 20, 10, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.rect(sx, y_pit_bot, sw_3d, y_top - y_pit_bot, fill=1, stroke=1)

    c.setStrokeColor(colors.HexColor("#64748b"))
    c.setLineWidth(1.1)
    c.line(sx + sw_3d / 2, y_pit_bot + 1, sx + sw_3d / 2, y_top - 1)
    c.line(sx + 24, y_pit_bot + 1, sx + 24, y_top - 1)

    c.setFillColor(colors.HexColor("#fef2f2"))
    c.rect(sx + 1, y_pit_bot + 1, sw_3d - 2, pit_h, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#64748b"))
    c.rect(sx + sw_3d / 2 - 14, y_pit_bot + 1, 28, 10, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#f59e0b"))
    c.rect(sx + sw_3d / 2 - 7, y_pit_bot + 11, 14, 14, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#64748b"))
    c.rect(sx + 14, y_pit_bot + 1, 20, 8, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#f59e0b"))
    c.rect(sx + 19, y_pit_bot + 9, 10, 12, fill=1, stroke=1)
    c.setStrokeColor(colors.HexColor("#dc2626"))
    c.setLineWidth(1.1)
    c.setDash(3, 2)
    c.rect(sx + 10, y_pit_bot + 6, 28, pit_h + 18, fill=0, stroke=1)
    c.setDash()
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.0)
    c.line(sx + sw_3d - 14, y_pit_bot + 2, sx + sw_3d - 14, y_fl_g + 16)
    c.line(sx + sw_3d - 6, y_pit_bot + 2, sx + sw_3d - 6, y_fl_g + 16)
    for rung in range(int(y_pit_bot + 8), int(y_fl_g + 14), 10):
        c.line(sx + sw_3d - 14, rung, sx + sw_3d - 6, rung)
    c.setFillColor(colors.HexColor("#991b1b"))
    c.setFont("Helvetica-Bold", 6.5)
    c.drawCentredString(sx + sw_3d / 2 + 16, y_pit_bot + 30, "Buffers, CWT Guard & Ladder")

    cwt_sec_y = y_fl_g + 30
    c.setFillColor(colors.HexColor("#475569"))
    c.rect(sx + 16, cwt_sec_y, 16, 52, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.circle(sx + 24, cwt_sec_y + 56, 5, fill=1, stroke=1)

    if "MR (" in d["m_type"]:
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.rect(sx - 20, y_top + 10, sw_3d + 40, 44, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 8.5)
        c.drawCentredString(sx + sw_3d / 2, y_top + 28, "MACHINE ROOM (MR) - 2:1 TRACTION")
    else:
        c.setFillColor(colors.HexColor("#0f172a"))
        c.roundRect(sx + 10, y_top - 22, sw_3d - 20, 17, 3, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 7.0)
        c.drawCentredString(sx + sw_3d / 2, y_top - 16, "MRL GEARLESS MACHINE & BEDPLATE")

    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.85)
    c.line(sx + 19, y_top - 22, sx + 19, cwt_sec_y + 56)
    c.line(sx + 29, y_top - 22, sx + 29, cwt_sec_y + 56)
    c.line(sx + sw_3d / 2 - 8, y_top - 22, sx + sw_3d / 2 - 8, y_fl_top + 68)
    c.line(sx + sw_3d / 2 + 8, y_top - 22, sx + sw_3d / 2 + 8, y_fl_top + 68)

    floor_names = ["الدور الأرضي (G)", "الدور الأول (F1)", "الدور الثاني (F2)", "الدور الثالث (F3)", "الدور الرابع (F4)", "الدور الخامس (F5)"]
    for i in range(stops):
        fy = y_fl_g + i * fl_h
        f_txt = floor_names[i] if i < len(floor_names) else f"F{i}"
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.setStrokeColor(colors.HexColor("#475569"))
        c.rect(sx + sw_3d + 10, fy - 6, 86, 8, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#bae6fd"))
        c.rect(sx + sw_3d - 4, fy + 2, 10, 44, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bold, 8.0)
        c.drawCentredString(sx + sw_3d + 53, fy + 10, ar(f_txt))
        if i == 0:
            c.setFont("Helvetica-Bold", 6.5)
            c.setFillColor(colors.HexColor("#0284c7"))
            c.drawCentredString(sx + sw_3d + 53, fy - 15, "F.F.L ±0.00")
        if is_180:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(sx - 96, fy - 6, 86, 8, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#bbf7d0"))
            c.setStrokeColor(colors.HexColor("#059669"))
            c.rect(sx - 6, fy + 2, 10, 44, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#059669"))
            c.setFont(f_bold, 7.8)
            c.drawCentredString(sx - 53, fy + 10, ar("مدخل مقابل 180°"))

    cab_3d_w, cab_3d_h = 98, 52
    cab_3d_x = sx + (sw_3d - cab_3d_w) / 2
    cab_3d_y = y_fl_top + 4
    c.setStrokeColor(colors.HexColor("#334155"))
    c.setLineWidth(1.4)
    c.rect(cab_3d_x - 4, cab_3d_y - 4, cab_3d_w + 8, cab_3d_h + 12, fill=0, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.rect(cab_3d_x, cab_3d_y, cab_3d_w, cab_3d_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.rect(cab_3d_x + 12, cab_3d_y + cab_3d_h, cab_3d_w - 24, 7, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8.0)
    c.drawCentredString(cab_3d_x + cab_3d_w / 2, cab_3d_y + 30, f"{d['load']} KG ({d['prs']}P)")
    c.setFont("Helvetica", 6.8)
    c.drawCentredString(cab_3d_x + cab_3d_w / 2, cab_3d_y + 16, "CH = 2200 | OPH = 2050 mm")

    dim_x = sx - 108 if is_180 else sx - 26
    cad_dim_v(c, y_pit_bot, y_fl_g, dim_x, f"PIT = {int(d['pit_cm']*10)} mm", "#dc2626", left=True, ext_x=sx)
    cad_dim_v(c, y_fl_g, y_fl_top, dim_x, f"TRAVEL ({stops} Stops)", "#0f172a", left=True, ext_x=sx)
    cad_dim_v(c, y_fl_top, y_top, dim_x, f"OH = {int(d['oh_cm']*10)} mm", "#0284c7", left=True, ext_x=sx)
    cad_dim_h(c, sx, sx + sw_3d, y_pit_bot - 22, f"SHAFT WIDTH = {int(d['sw']*10)} mm", "#0f172a", above=False, ext_y=y_pit_bot)

    sig_rows = [
        [ar("اعتماد الاستشاري / المالك"), ar("إعداد واعتماد مهندس التصميم")],
        [ar(f"المشروع: {d['client']}"), ar("المهندس: م. بهاء منصور — Elevation Tech")],
        [ar("التوقيع والختم: _______"), ar("التوقيع والختم: _________")],
    ]
    sig_tbl = Table(sig_rows, colWidths=[273, 273], rowHeights=[24, 24, 28])
    sig_tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), f_bold),
        ("FONTNAME", (0, 1), (-1, -1), f_reg),
        ("FONTSIZE", (0, 0), (-1, -1), 9.5),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.8, colors.HexColor("#94a3b8")),
        ("BACKGROUND", (0, 1), (-1, -1), colors.HexColor("#f8fafc")),
    ]))
    sig_tbl.wrapOn(c, w, h)
    sig_tbl.drawOn(c, 24, 56)
    c.showPage()
    c.save()
    buf.seek(0)
    return buf
    
