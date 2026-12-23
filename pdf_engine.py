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
    if not text:
        return ""
    return get_display(arabic_reshaper.reshape(str(text)))

def register_arabic_font():
    found_reg, found_bold = None, None
    for root, _, files in os.walk("/usr/share/fonts"):
        for f in files:
            fl = f.lower()
            if ("amiri" in fl or "notosansarabic" in fl or "notonaskharabic" in fl) and fl.endswith(".ttf"):
                full = os.path.join(root, f)
                if "bold" in fl:
                    found_bold = full
                elif not found_reg:
                    found_reg = full
    if found_reg:
        pdfmetrics.registerFont(TTFont("ArFont", found_reg))
        pdfmetrics.registerFont(TTFont("ArFontBold", found_bold or found_reg))
        return "ArFont", "ArFontBold"
    return "Helvetica", "Helvetica-Bold"

def draw_header_footer(c, w, h, f_reg, f_bold, page_num, total_pages, doc_title):
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(24, h - 72, w - 48, 52, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.rect(24, h - 75, w - 48, 3, fill=1, stroke=0)

    logo_path = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_path:
        c.setFillColor(colors.white)
        c.roundRect(w - 84, h - 67, 52, 42, 5, fill=1, stroke=0)
        c.drawImage(logo_path, w - 81, h - 64, width=46, height=36, preserveAspectRatio=True, mask='auto')

    rx = w - 94 if logo_path else w - 34
    c.setFillColor(colors.white)
    c.setFont(f_bold, 13)
    c.drawRightString(rx, h - 40, ar("شركة Elevation Tech لهندسة وتركيبات المصاعد"))
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.setFont(f_reg, 9)
    c.drawRightString(rx, h - 57, ar(f"{doc_title} | كود البناء السعودي SBC 1101 & EN 81-20"))

    c.setFillColor(colors.HexColor("#e0f2fe"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(34, h - 40, "ELEVATION TECH • KSA")
    c.setFont("Helvetica", 8)
    c.drawString(34, h - 56, f"Issue Date: {datetime.now().strftime('%Y-%m-%d')}")

    c.saveState()
    c.translate(w / 2, h / 2)
    c.rotate(32)
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setFillAlpha(0.18)
    c.setFont("Helvetica-Bold", 46)
    c.drawCentredString(0, 0, "ELEVATION TECH")
    c.restoreState()

    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(0.9)
    c.line(24, 34, w - 24, 34)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont(f_reg, 8)
    c.drawRightString(w - 24, 21, ar("Elevation Tech للمصاعد • الرياض، المملكة العربية السعودية • معتمد وفق SBC 1101"))
    c.setFont("Helvetica-Bold", 8)
    c.drawString(24, 21, f"Page {page_num} of {total_pages}")

def draw_dim_h(c, x1, x2, y, text, col="#0f172a", above=True, fs=6.4):
    c.saveState()
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.6)
    c.line(x1, y, x2, y)
    c.line(x1, y - 3, x1, y + 3)
    c.line(x2, y - 3, x2, y + 3)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString((x1 + x2) / 2, y + (3.5 if above else -8), str(text))
    c.restoreState()

def draw_dim_v(c, y1, y2, x, text, col="#0f172a", left=True, fs=6.4):
    c.saveState()
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.6)
    c.line(x, y1, x, y2)
    c.line(x - 3, y1, x + 3, y1)
    c.line(x - 3, y2, x + 3, y2)
    c.translate(x + (-4.5 if left else 8), (y1 + y2) / 2)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString(0, 0, str(text))
    c.restoreState()

def build_shop_drawing_pdf(d):
    buf = io.BytesIO()
    f_reg, f_bold = register_arabic_font()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    # ==================== PAGE 1: CONSULTANT-GRADE TECHNICAL SPECS ====================
    draw_header_footer(c, w, h, f_reg, f_bold, 1, 3, "التقرير الهندسي والمواصفات الفنية المعتمدة")

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(1.1)
    c.roundRect(24, h - 142, w - 48, 56, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 10.5)
    c.drawRightString(w - 36, h - 104, ar(f"العميل / المشروع: {d['client']}"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 9.5)
    c.drawRightString(w - 36, h - 122, ar(f"الموقع: {d['location']}"))
    c.drawString(36, h - 104, ar(f"هيكل البئر: {d['shaft_mat']}"))
    c.setFont("Helvetica-Bold", 9)
    c.drawString(36, h - 122, f"Doc Ref: ET-{datetime.now().strftime('%Y%m%d')}")

    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont(f_reg, 9.5)
    c.drawRightString(w - 24, h - 163, ar("تتشرف شركة Elevation Tech بتقديم جدول المواصفات الفنية والمخطط التنفيذي المعتمد للمصعد،"))
    c.drawRightString(w - 24, h - 178, ar("والمصمم هندسياً بواحدة الملليمتر (mm) طبقاً لكود البناء السعودي (SBC 1101) والكود الأوروبي (EN 81-20):"))

    kw_est = round((d['load'] * float(d['speed'].split()[0]) * 9.81) / 1600, 1)
    rows = [
        [ar("القيمة المعتمدة"), ar("البند الهندسي"), ar("القيمة المعتمدة"), ar("البند الهندسي")],
        [f"{int(d['cab_w']*10)} x {int(d['cab_d']*10)} x 2200 mm", ar("أبعاد الكابينة الصافية (W×D×H)"), f"{int(d['sw']*10)} x {int(d['sd']*10)} mm", ar("أبعاد البئر الصافية (mm)")],
        [f"{d['stops']} Stops | {d['speed']}", ar("عدد الوقفات والسرعة"), f"{d['load']} kg ({d['prs']} Persons)", ar("الحمولة والسعة")],
        [f"{int(d['door_op']*10)} x 2050 mm", ar("مقاس فتحة الباب (W×H)"), ar(d['m_type']), ar("نظام الجر والماكينة")],
        [f"Pit: {int(d['pit_cm']*10)} | OH: {int(d['oh_cm']*10)} mm", ar("عمق الحفرة والعلوي"), f"{d['car_rail']} / {d['cwt_rail']}", ar("سكك الكابينة / الثقل")],
        [f"~{kw_est} kW | 3Ph-380V-60Hz", ar("قدرة الموتور والتغذية"), "2:1 Roping | 5 x Ø8 mm", ar("نسبة التعليق وحبال الجر")],
        [ar(d['cw']), ar("موقع ثقل الموازنة (45% Bal)"), ar(d['doors_cfg']), ar("توزيع الأبواب")],
        [f"R1 = {d['r1_kn']} kN | R2 = {d['r2_kn']} kN", ar("ردود أفعال الحفرة (Pit Loads)"), "EN 81-20 Bi-Directional", ar("منظم السرعة والبراشوت")],
    ]
    tbl = Table(rows, colWidths=[152, 121, 152, 121], rowHeights=26)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), f_bold),
        ("FONTNAME", (0, 1), (-1, -1), f_reg),
        ("FONTSIZE", (0, 0), (-1, -1), 8.6),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    tbl.wrapOn(c, w, h)
    tbl.drawOn(c, 24, h - 412)

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.roundRect(24, 62, w - 48, 112, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 10)
    c.drawRightString(w - 36, 158, ar("اشتراطات الأعمال المدنية والكهربائية قبل التركيب (Civil & MEP Requirements):"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 9)
    notes = [
        "1. يجب أن يكون البئر خالياً تماماً من أي مواسير مياه أو صرف صحي أو تمديدات غير خاصة بالمصعد.",
        "2. تنفيذ عزل مائي كامل للحفرة (Pit) مع توفير سلم صيانة قياسي وحاجز حماية (Pit Guard) بارتفاع 2500 مم.",
        "3. توفير قاطع كهربائي رئيسي 3 فاز (380V/60Hz) مع خط تأريض مستقل (Earthing < 2 Ohm).",
        "4. الالتزام بالشاقولية التامة لجدران البئر بحد أقصى انحراف لا يتجاوز ±15 مم لكامل الارتفاع."
    ]
    for idx, n in enumerate(notes):
        c.drawRightString(w - 36, 139 - idx * 17, ar(n))

    c.showPage()
    # ==================== PAGE 2: AUTOCAD WORKSHOP DRAWING ====================
    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    draw_header_footer(c, lw, lh, f_reg, f_bold, 2, 3, "المسقط الأفقي التنفيذي للبئر (AutoCAD Workshop Drawing)")

    bx, by, bw, bh = 24, 44, lw - 48, lh - 124
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.4)
    c.rect(bx, by, bw, bh)
    c.setLineWidth(0.6)
    c.rect(bx + 14, by + 14, bw - 28, bh - 28)

    tb_w = 225
    tb_x, tb_y, tb_h = bx + bw - 14 - tb_w, by + 14, bh - 28
    cad_w = tb_x - (bx + 14)

    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 7.5)
    for i, ch in enumerate("ABCDEFG"):
        gx = bx + 14 + (i + 0.5) * (cad_w / 7)
        c.drawCentredString(gx, by + bh - 10, ch)
        c.drawCentredString(gx, by + 4, ch)
    for i, num in enumerate(["5", "4", "3", "2", "1"]):
        gy = by + 14 + (4 - i + 0.5) * ((bh - 28) / 5)
        c.drawCentredString(bx + 7, gy - 2, num)
        c.drawCentredString(bx + bw - 7, gy - 2, num)

    # Factory Title Block
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.1)
    c.rect(tb_x, tb_y, tb_w, tb_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(tb_x, tb_y + tb_h - 32, tb_w, 32, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8)
    is_steel = "Steel" in d["shaft_mat"] or "حديد" in d["shaft_mat"]
    scheme_code = f"{'STEEL' if is_steel else 'CONC'} {int(d['sw']*10)}.{int(d['sd']*10)}.{int(d['cab_w']*10)}.{int(d['cab_d']*10)}"
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 13, "LIFT SCHEME NAME")
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 26, scheme_code)

    def tb_row(y_top, h_r, lbl, val, lbl2=None, val2=None):
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.6)
        c.line(tb_x, y_top - h_r, tb_x + tb_w, y_top - h_r)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 6.2)
        c.drawString(tb_x + 6, y_top - 8.5, lbl)
        c.setFillColor(colors.HexColor("#0f172a"))
        has_ar1 = any("\u0600" <= ch <= "\u06FF" for ch in str(val))
        c.setFont(f_bold if has_ar1 else "Helvetica-Bold", 7.6)
        c.drawString(tb_x + 6, y_top - 19.5, ar(str(val)) if has_ar1 else str(val))
        if lbl2:
            mid = tb_x + tb_w / 2
            c.line(mid, y_top, mid, y_top - h_r)
            c.setFillColor(colors.HexColor("#475569"))
            c.setFont("Helvetica-Bold", 6.2)
            c.drawString(mid + 6, y_top - 8.5, lbl2)
            c.setFillColor(colors.HexColor("#0f172a"))
            has_ar2 = any("\u0600" <= ch <= "\u06FF" for ch in str(val2))
            c.setFont(f_bold if has_ar2 else "Helvetica-Bold", 7.6)
            c.drawString(mid + 6, y_top - 19.5, ar(str(val2)) if has_ar2 else str(val2))

    y_cur = tb_y + tb_h - 32
    tb_row(y_cur, 24, "CUSTOMER / PROJECT", d["client"][:26]); y_cur -= 24
    tb_row(y_cur, 24, "DATE", datetime.now().strftime("%d/%m/%Y"), "SHAFT (mm)", f"{int(d['sw']*10)} x {int(d['sd']*10)}"); y_cur -= 24
    tb_row(y_cur, 24, "ROPING / DRIVE", f"2:1 | {d['m_type'].split()[0]}", "DOOR OP", f"{int(d['door_op']*10)} mm"); y_cur -= 24
    tb_row(y_cur, 24, "DOOR TYPE", "CENTER" if "وسطي" in d["dtype"] else "TELESCOPIC", "DOORS", d["doors_cfg"].split()[-1]); y_cur -= 24
    tb_row(y_cur, 32, "CAR RAIL", f"{d['car_rail']} (16-75-90)", "CW RAIL", f"{d['cwt_rail']} (9-65-75)"); y_cur -= 32
    tb_row(y_cur, 24, "CAPACITY", f"{d['load']} KG ({d['prs']}P)", "SPEED / STOPS", f"{d['speed']} | {d['stops']}F"); y_cur -= 24
    tb_row(y_cur, 24, "OVER HEAD (OH)", f"{int(d['oh_cm']*10)} mm", "PIT DEPTH", f"{int(d['pit_cm']*10)} mm")

    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.rect(tb_x + 92, tb_y + tb_h - 157, 14, 2.5, fill=1, stroke=0)
    c.rect(tb_x + 97.5, tb_y + tb_h - 154.5, 3, 9, fill=1, stroke=0)

    logo_p = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_p:
        c.drawImage(logo_p, tb_x + (tb_w - 82) / 2, tb_y + 44, width=82, height=54, preserveAspectRatio=True, mask='auto')
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.line(tb_x, tb_y + 40, tb_x + tb_w, tb_y + 40)
    c.line(tb_x + tb_w / 2, tb_y + 40, tb_x + tb_w / 2, tb_y + 16)
    c.line(tb_x, tb_y + 16, tb_x + tb_w, tb_y + 16)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 6.2)
    c.drawString(tb_x + 6, tb_y + 30, "Approved by")
    c.drawString(tb_x + tb_w / 2 + 6, tb_y + 30, "Designed by: Eng. Bahaa")
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 7.6)
    c.drawCentredString(tb_x + tb_w / 2, tb_y + 5, "ELEVATION TECH • RIYADH KSA")

    # ==================== TRUE-SCALE AUTOCAD SHAFT PLAN ====================
    sc = min(208 / d["sw"], 208 / d["sd"])
    W, D = d["sw"] * sc, d["sd"] * sc
    cw_px, cd_px, dop_px = d["cab_w"] * sc, d["cab_d"] * sc, d["door_op"] * sc
    ox = bx + 14 + (cad_w - W) / 2 + 4
    oy = by + 14 + ((bh - 28) - D) / 2 + 12
    wt = 15
    is_tele = "تلسكوبي" in d["dtype"] or "Telescopic" in d["dtype"]
    is_180 = "180°" in d["doors_cfg"]
    is_rear = "خلف" in d["cw"]
    is_right = "يمين" in d["cw"]

    if is_steel:
        c.setFillColor(colors.HexColor("#e0f2fe"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.setLineWidth(1.0)
        c.rect(ox - 6, oy - 6, W + 12, D + 12, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        for sx_c in [ox - 12, ox + W]:
            for sy_c in [oy - 12, oy + D]:
                c.rect(sx_c, sy_c, 12, 12, fill=1, stroke=1)
                c.line(sx_c, sy_c, sx_c + 12, sy_c + 12)
        c.setFont("Helvetica-Bold", 6.2)
        c.drawString(ox - 12, oy + D + 16, "STEEL TOWER: 4x SHS 150x150mm + CLADDING")
    else:
        c.setFillColor(colors.HexColor("#f1f5f9"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1.3)
        c.rect(ox - wt, oy - wt, W + wt * 2, D + wt * 2, fill=1, stroke=1)
        c.saveState()
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.5)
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

    cx = ox + (W - cw_px) / 2 + (-10 if is_right else (10 if not is_rear else 0))
    cy = oy + (D - cd_px) / 2 if is_180 else oy + 26
    ry = cy + cd_px / 2

    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.setStrokeColor(colors.HexColor("#334155"))
    c.rect(cx - 5, ry - 7, cw_px + 10, 14, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.5)
    c.rect(cx, cy, cw_px, cd_px, fill=1, stroke=1)
    c.setLineWidth(0.6)
    c.rect(cx + 4, cy + 4, cw_px - 8, cd_px - 8, fill=0, stroke=1)

    c.saveState()
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(0.55)
    c.setDash(6, 3)
    c.line(cx + cw_px / 2, oy - 8, cx + cw_px / 2, oy + D + 8)
    c.line(ox - 8, ry, ox + W + 8, ry)
    c.restoreState()

    draw_dim_h(c, cx + 4, cx + cw_px - 4, cy + cd_px * 0.72, f"CW {int(d['cab_w']*10)}", "#dc2626", above=True)
    draw_dim_v(c, cy + 4, cy + cd_px - 4, cx + cw_px * 0.76, f"CD {int(d['cab_d']*10)}", "#dc2626", left=False)

    # Car T-Rails (Left & Right of Cabin) -> Horizontal CAR DBG
    rl_x, rr_x = cx - 9, cx + cw_px + 9
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.rect(ox, ry - 8, rl_x - ox - 4, 16, fill=1, stroke=1)
    c.rect(rr_x + 4, ry - 8, (ox + W) - (rr_x + 4), 16, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(rl_x - 4, ry - 6, 3, 12, fill=1, stroke=0)
    c.rect(rl_x - 1, ry - 2, 7, 4, fill=1, stroke=0)
    c.rect(rr_x + 1, ry - 6, 3, 12, fill=1, stroke=0)
    c.rect(rr_x - 6, ry - 2, 7, 4, fill=1, stroke=0)

    draw_dim_h(c, ox, rl_x, ry + 15, f"BRK {int((rl_x-ox)/sc*10)}", "#475569", above=True, fs=5.8)
    draw_dim_h(c, rr_x, ox + W, ry + 15, f"BRK {int((ox+W-rr_x)/sc*10)}", "#475569", above=True, fs=5.8)
    draw_dim_h(c, rl_x, rr_x, oy + D + wt + 15, f"CAR DBG {int((d['cab_w']+18)*10)}", "#1e3a8a", above=True)
    # Counterweight + T-Rails + Vertical CW DBG on Left
    if not is_rear:
        cwt_x = (ox + W - 24) if is_right else (ox + 14)
        cwt_h = cd_px * 0.68
        cy1, cy2 = ry - cwt_h / 2, ry + cwt_h / 2
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(cwt_x, cy1, 10, cwt_h, fill=1, stroke=1)
        wx = (ox + W) if is_right else ox
        for ty in [cy1 - 4, cy2 + 4]:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(min(wx, cwt_x), ty - 3, abs(cwt_x - wx) + 10, 6, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.rect(cwt_x + 2, ty - 2, 6, 4, fill=1, stroke=0)
        lx_dim = ox - wt - 12
        draw_dim_v(c, cy2 + 4, oy + D, lx_dim, f"{int((oy+D-cy2-4)/sc*10)}", "#0f172a", left=True, fs=6)
        draw_dim_v(c, cy1 - 4, cy2 + 4, lx_dim, f"CW DBG {int(cwt_h/sc*10)}", "#1e3a8a", left=True, fs=6)
        draw_dim_v(c, oy, cy1 - 4, lx_dim, f"{int((cy1-4-oy)/sc*10)}", "#0f172a", left=True, fs=6)
    else:
        cwt_w = cw_px * 0.62
        cx1, cx2, cwt_y = ox + (W - cwt_w) / 2, ox + (W + cwt_w) / 2, oy + D - 22
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.rect(cx1, cwt_y, cwt_w, 10, fill=1, stroke=1)

    # Distinct Landing Door (Outer) vs Car Door (Inner + Door Pocket + 30mm Gap)
    def draw_cad_door(dx, dy, dw, top=False):
        y_ld = dy if top else dy - wt
        c.setFillColor(colors.HexColor("#334155"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(dx - 6, y_ld, 6, wt, fill=1, stroke=1)
        c.rect(dx + dw, y_ld, 6, wt, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#dcfce7"))
        c.setStrokeColor(colors.HexColor("#059669"))
        c.setLineWidth(1.2)
        c.rect(dx, y_ld + 3, dw, wt - 6, fill=1, stroke=1)
        y_cd = (cy + cd_px) if top else (cy - 8)
        c.setFillColor(colors.HexColor("#0284c7"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(dx - 10, y_cd, dw + 20, 8, fill=1, stroke=1)
        c.setStrokeColor(colors.white)
        c.setLineWidth(0.9)
        ym = y_cd + 4
        if is_tele:
            c.line(dx + 6, ym, dx + dw - 6, ym)
            c.line(dx + 6, ym, dx + 11, ym + 2)
        else:
            mid_d = dx + dw / 2
            c.line(mid_d, y_cd, mid_d, y_cd + 8)
            c.line(mid_d - 3, ym, dx + 6, ym)
            c.line(mid_d + 3, ym, dx + dw - 6, ym)

    sx_door = ox + (W - dop_px) / 2
    draw_cad_door(sx_door, oy, dop_px, top=False)
    if is_180:
        draw_cad_door(sx_door, oy + D, dop_px, top=True)

    # Perimeter AutoCAD Dimension Chains
    jamb_l = int((d["sw"] - d["door_op"]) * 5)
    jamb_r = int(d["sw"] * 10 - d["door_op"] * 10 - jamb_l)
    draw_dim_h(c, ox, sx_door, oy - wt - 13, f"{jamb_l}", "#0f172a", above=False)
    draw_dim_h(c, sx_door, sx_door + dop_px, oy - wt - 13, f"OPENING {int(d['door_op']*10)}", "#059669", above=False)
    draw_dim_h(c, sx_door + dop_px, ox + W, oy - wt - 13, f"{jamb_r}", "#0f172a", above=False)
    draw_dim_h(c, ox, ox + W, oy - wt - 28, f"SHAFT WIDTH {int(d['sw']*10)} mm", "#0284c7", above=False)

    rx1, rx2 = ox + W + wt + 11, ox + W + wt + 26
    draw_dim_v(c, oy, cy, rx1, f"{int((cy-oy)/sc*10)}", "#475569", left=False, fs=6)
    draw_dim_v(c, cy, cy + cd_px, rx1, f"CD {int(d['cab_d']*10)}", "#0f172a", left=False, fs=6)
    draw_dim_v(c, cy + cd_px, oy + D, rx1, f"{int((oy+D-cy-cd_px)/sc*10)}", "#475569", left=False, fs=6)
    draw_dim_v(c, oy, oy + D, rx2, f"SHAFT DEPTH {int(d['sd']*10)} mm", "#0284c7", left=False)

    c.showPage()

    # ==================== PAGE 3: CONSULTANT ELEVATION SECTION A-A ====================
    c.setPageSize(A4)
    draw_header_footer(c, w, h, f_reg, f_bold, 3, 3, "المقطع الرأسي الهندسي للبئر (Elevation Section A-A)")

    stops = d["stops"]
    sx, sw_3d = 185, 195
    y_pit_bot = 232
    pit_h = 54
    y_fl_g = y_pit_bot + pit_h
    fl_h = min(78, int(320 / max(1, stops - 1)))
    y_fl_top = y_fl_g + (stops - 1) * fl_h
    oh_h = 82
    y_top = y_fl_top + oh_h

    if is_steel:
        c.setFillColor(colors.HexColor("#f0f9ff"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.setLineWidth(1.5)
        c.rect(sx, y_pit_bot, sw_3d, y_top - y_pit_bot, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        c.rect(sx - 6, y_pit_bot, 6, y_top - y_pit_bot, fill=1, stroke=1)
        c.rect(sx + sw_3d, y_pit_bot, 6, y_top - y_pit_bot, fill=1, stroke=1)
    else:
        c.setFillColor(colors.HexColor("#f8fafc"))
        c.setStrokeColor(colors.HexColor("#1e293b"))
        c.setLineWidth(1.8)
        c.rect(sx, y_pit_bot, sw_3d, y_top - y_pit_bot, fill=1, stroke=1)

    c.setStrokeColor(colors.HexColor("#64748b"))
    c.setLineWidth(1.1)
    c.line(sx + sw_3d / 2, y_pit_bot + 2, sx + sw_3d / 2, y_top - 2)
    c.line(sx + 22, y_pit_bot + 2, sx + 22, y_top - 2)

    # Pit Buffers + EN 81-20 Counterweight Pit Guard Screen (2500mm)
    c.setFillColor(colors.HexColor("#fef2f2"))
    c.rect(sx + 1, y_pit_bot + 1, sw_3d - 2, pit_h, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#94a3b8"))
    c.rect(sx + sw_3d / 2 - 16, y_pit_bot + 1, 32, 10, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#f59e0b"))
    c.rect(sx + sw_3d / 2 - 8, y_pit_bot + 11, 16, 15, fill=1, stroke=1)
    c.setStrokeColor(colors.HexColor("#dc2626"))
    c.setLineWidth(1.2)
    c.setDash(3, 2)
    c.rect(sx + 10, y_pit_bot + 6, 24, pit_h + 18, fill=0, stroke=1)
    c.setDash()
    c.setFillColor(colors.HexColor("#991b1b"))
    c.setFont("Helvetica-Bold", 7)
    c.drawCentredString(sx + sw_3d / 2 + 18, y_pit_bot + 30, "Buffers & CWT Pit Guard")

    cwt_sec_y = y_fl_g + 30
    c.setFillColor(colors.HexColor("#475569"))
    c.rect(sx + 15, cwt_sec_y, 14, 52, fill=1, stroke=1)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.9)
    c.line(sx + 22, cwt_sec_y + 52, sx + 22, y_top - 22)
    c.line(sx + sw_3d / 2 - 6, y_fl_top + 68, sx + sw_3d / 2 - 6, y_top - 22)
    c.line(sx + sw_3d / 2 + 6, y_fl_top + 68, sx + sw_3d / 2 + 6, y_top - 22)

    # Clear Machine Header (No Clipping!)
    if "MR (" in d["m_type"]:
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.rect(sx - 20, y_top, sw_3d + 40, 44, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 8.5)
        c.drawCentredString(sx + sw_3d / 2, y_top + 18, "MACHINE ROOM (MR)")
    else:
        c.setFillColor(colors.HexColor("#0f172a"))
        c.roundRect(sx + 12, y_top - 24, sw_3d - 24, 18, 3, fill=1, stroke=0)
        c.setFillColor(colors.white)
        c.setFont("Helvetica-Bold", 7.2)
        c.drawCentredString(sx + sw_3d / 2, y_top - 18, "GMR GEARLESS TRACTION UNIT")

    # Floors with Proper Arabic Labels + F.F.L ±0.00 Datum
    floor_names = ["الدور الأرضي (G)", "الدور الأول (F1)", "الدور الثاني (F2)", "الدور الثالث (F3)", "الدور الرابع (F4)", "الدور الخامس (F5)"]
    for i in range(stops):
        fy = y_fl_g + i * fl_h
        f_txt = floor_names[i] if i < len(floor_names) else f"F{i}"
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.setStrokeColor(colors.HexColor("#475569"))
        c.rect(sx + sw_3d, fy - 6, 92, 8, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#bae6fd"))
        c.rect(sx + sw_3d - 6, fy + 2, 8, 44, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bold, 8.2)
        c.drawCentredString(sx + sw_3d + 46, fy + 10, ar(f_txt))
        if i == 0:
            c.setFont("Helvetica-Bold", 6.5)
            c.setFillColor(colors.HexColor("#0284c7"))
            c.drawCentredString(sx + sw_3d + 46, fy - 15, "F.F.L ±0.00")

        if is_180:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(sx - 92, fy - 6, 92, 8, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#bbf7d0"))
            c.setStrokeColor(colors.HexColor("#059669"))
            c.rect(sx - 2, fy + 2, 8, 44, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#059669"))
            c.setFont(f_bold, 8)
            c.drawCentredString(sx - 46, fy + 10, ar("مدخل مقابل 180°"))

    cab_3d_w, cab_3d_h = 96, 52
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
    c.setFont("Helvetica-Bold", 8)
    c.drawCentredString(cab_3d_x + cab_3d_w / 2, cab_3d_y + 30, f"{d['load']} KG ({d['prs']}P)")
    c.setFont("Helvetica", 7)
    c.drawCentredString(cab_3d_x + cab_3d_w / 2, cab_3d_y + 16, f"CH = 2200 mm")

    dim_x = sx - 106 if is_180 else sx - 24
    draw_dim_v(c, y_pit_bot, y_fl_g, dim_x, f"PIT = {int(d['pit_cm']*10)} mm", "#dc2626", left=True)
    draw_dim_v(c, y_fl_g, y_fl_top, dim_x, f"TRAVEL ({stops} Stops)", "#0f172a", left=True)
    draw_dim_v(c, y_fl_top, y_top, dim_x, f"OH = {int(d['oh_cm']*10)} mm", "#0284c7", left=True)
    draw_dim_h(c, sx, sx + sw_3d, y_pit_bot - 18, f"SHAFT WIDTH = {int(d['sw']*10)} mm", "#0f172a", above=False)

    sig_rows = [
        [ar("اعتماد العميل / الاستشاري"), ar("إعداد واعتماد مهندس التصميم")],
        [ar(f"الاسم: {d['client']}"), ar("المهندس: م. بهاء منصور — Elevation Tech")],
        [ar("التوقيع والختم: _______"), ar("التوقيع والختم: _________")],
    ]
    sig_tbl = Table(sig_rows, colWidths=[273, 273], rowHeights=[25, 25, 35])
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
    sig_tbl.drawOn(c, 24, 58)

    c.showPage()
    c.save()
    buf.seek(0)
    return buf
    
