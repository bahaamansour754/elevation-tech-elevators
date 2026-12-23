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
    reshaped = arabic_reshaper.reshape(str(text))
    return get_display(reshaped)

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
    # Top Navy Banner
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(0, h - 68, w, 68, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.rect(0, h - 71, w, 3, fill=1, stroke=0)

    logo_path = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_path:
        c.setFillColor(colors.white)
        c.roundRect(w - 92, h - 60, 66, 52, 6, fill=1, stroke=0)
        c.drawImage(logo_path, w - 89, h - 57, width=60, height=46, preserveAspectRatio=True, mask='auto')

    rx = w - 104 if logo_path else w - 28
    c.setFillColor(colors.white)
    c.setFont(f_bold, 14)
    c.drawRightString(rx, h - 28, ar("ELEVATION TECH — هندسة وتركيبات المصاعد"))
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.setFont(f_reg, 9.5)
    c.drawRightString(rx, h - 45, ar(f"{doc_title} | كود البناء السعودي SBC 1101 & EN 81-20"))

    c.setFillColor(colors.HexColor("#e0f2fe"))
    c.setFont(f_bold, 9)
    c.drawString(26, h - 28, "Riyadh • KSA")
    c.setFont(f_reg, 8.5)
    c.drawString(26, h - 44, f"Date: {datetime.now().strftime('%Y-%m-%d')}")

    # Watermark
    if logo_path:
        c.saveState()
        c.setFillAlpha(0.06)
        c.drawImage(logo_path, (w - 220) / 2, (h - 180) / 2, width=220, height=180, preserveAspectRatio=True, mask='auto')
        c.restoreState()

    # Footer
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1)
    c.line(26, 36, w - 26, 36)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont(f_reg, 8)
    c.drawRightString(w - 26, 22, ar("شركة Elevation Tech للمصاعد • الرياض, المملكة العربية السعودية • معتمد وفق SBC 1101"))
    c.drawString(26, 22, f"Page {page_num} of {total_pages}")

def draw_dim_h(c, x1, x2, y, text, f_bold, col="#0f172a", above=True):
    c.saveState()
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.7)
    c.line(x1, y, x2, y)
    c.line(x1, y - 4, x1, y + 4)
    c.line(x2, y - 4, x2, y + 4)
    c.setFont(f_bold, 7.5)
    c.drawCentredString((x1 + x2) / 2, y + (5 if above else -10), text)
    c.restoreState()

def draw_dim_v(c, y1, y2, x, text, f_bold, col="#0f172a", left=True):
    c.saveState()
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.7)
    c.line(x, y1, x, y2)
    c.line(x - 4, y1, x + 4, y1)
    c.line(x - 4, y2, x + 4, y2)
    c.translate(x + (-6 if left else 10), (y1 + y2) / 2)
    c.rotate(90)
    c.setFont(f_bold, 7.5)
    c.drawCentredString(0, 0, text)
    c.restoreState()

def build_shop_drawing_pdf(d):
    buf = io.BytesIO()
    f_reg, f_bold = register_arabic_font()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    # ==================== PAGE 1: COVER & TECHNICAL SPECS ====================
    draw_header_footer(c, w, h, f_reg, f_bold, 1, 3, "التقرير الهندسي والمخطط التنفيذي (Shop Drawing)")

    # Client Card Box
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(1.2)
    c.roundRect(28, h - 148, w - 56, 62, 8, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 11)
    c.drawRightString(w - 40, h - 106, ar(f"اسم العميل / المشروع: {d['client']}"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 10)
    c.drawRightString(w - 40, h - 125, ar(f"عنوان المشروع / الموقع: {d['location']}"))
    c.drawString(40, h - 106, ar(f"هيكل البئر: {d['shaft_mat']}"))
    c.drawString(40, h - 125, f"Ref: ET-{datetime.now().strftime('%Y%m%d')}")

    # Intro Paragraph
    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont(f_reg, 10)
    c.drawRightString(w - 28, h - 170, ar("تتشرف شركة Elevation Tech بتقديم المخطط التنفيذي وجدول المواصفات الفنية المعتمدة للمصعد,"))
    c.drawRightString(w - 28, h - 186, ar("والمصمم هندسياً طبقاً لاشتراطات كود البناء السعودي (SBC 1101) والكود الأوروبي (EN 81-20):"))

    # Full Specifications Table
    rows = [
        [ar("القيمة المعتمدة"), ar("البند الهندسي"), ar("القيمة المعتمدة"), ar("البند الهندسي")],
        [ar(f"{d['cab_w']} × {d['cab_d']} سم"), ar("أبعاد الكابينة الصافية"), ar(f"{d['sw']} × {d['sd']} سم"), ar("أبعاد البئر الصافية")],
        [ar(f"{d['stops']} وقفات | {d['speed']}"), ar("عدد الوقفات والسرعة"), ar(f"{d['load']} كجم ({d['prs']} أشخاص)"), ar("الحمولة والسعة")],
        [ar(f"{d['dtype']} ({d['door_op']} سم)"), ar("نوع وفتحة الباب"), ar(d['m_type']), ar("نظام الجر والماكينة")],
        [ar(f"{d['pit_cm']} سم / {d['oh_cm']} سم"), ar("الحفرة (Pit) / العلوي (OH)"), ar(f"{d['car_rail']} / {d['cwt_rail']}"), ar("سكك الكابينة / الثقل")],
        [ar(d['cw']), ar("موقع ثقل الموازنة"), ar(d['doors_cfg']), ar("توزيع الأبواب")],
        [ar(f"R1 ≈ {d['r1_kn']} kN | R2 ≈ {d['r2_kn']} kN"), ar("أحمال ردود الأفعال بالحفرة"), ar("3 Phase - 380V / 60Hz"), ar("التغذية الكهربائية")],
    ]
    tbl = Table(rows, colWidths=[150, 120, 150, 118], rowHeights=28)
    tbl.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e3a8a")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), f_bold),
        ("FONTNAME", (0, 1), (-1, -1), f_reg),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.7, colors.HexColor("#cbd5e1")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
    ]))
    tbl.wrapOn(c, w, h)
    tbl.drawOn(c, 28, h - 410)

    # Engineering Notes Box
    c.setFillColor(colors.HexColor("#eff6ff"))
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.roundRect(28, 70, w - 56, 115, 8, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 10)
    c.drawRightString(w - 40, 168, ar("اشتراطات الأعمال المدنية والكهربائية قبل التركيب (Civil & MEP Requirements):"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 9)
    notes = [
        "1. يجب أن يكون البئر خالياً تماماً من أي مواسير مياه أو صرف صحي أو تمديدات غير خاصة بالمصعد.",
        "2. تنفيذ عزل مائي كامل للحفرة (Pit) مع توفير سلم صيانة قياسي وإضاءة داخلية في البئر.",
        "3. توفير قاطع كهربائي رئيسي 3 فاز (380V/60Hz) مع خط تأريض مستقل (Earthing < 2 Ohm).",
        "4. الالتزام بالشاقولية التامة لجدران البئر بحد أقصى انحراف لا يتجاوز ±15 مم لكامل الارتفاع."
    ]
    for idx, n in enumerate(notes):
        c.drawRightString(w - 40, 148 - idx * 18, ar(n))

    c.showPage()

    # ==================== PAGE 2: AUTOCAD-GRADE WORKSHOP DRAWING ====================
    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    draw_header_footer(c, lw, lh, f_reg, f_bold, 2, 3, "المسقط الأفقي التنفيذي للبئر (AutoCAD Workshop Drawing)")

    # Outer Drawing Border & Engineering Grid (A-G / 1-5)
    bx, by, bw, bh = 24, 46, lw - 48, lh - 124
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.5)
    c.rect(bx, by, bw, bh)
    c.setLineWidth(0.7)
    c.rect(bx + 14, by + 14, bw - 28, bh - 28)

    tb_w = 225
    tb_x, tb_y, tb_h = bx + bw - 14 - tb_w, by + 14, bh - 28
    cad_w = tb_x - (bx + 14)

    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 7.5)
    for i, ch in enumerate("ABCDEFG"):
        gx = bx + 14 + (i + 0.5) * (cad_w / 7)
        c.drawCentredString(gx, by + bh - 10, ch)
        c.drawCentredString(gx, by + 4, ch)
    for i, num in enumerate(["5", "4", "3", "2", "1"]):
        gy = by + 14 + (4 - i + 0.5) * ((bh - 28) / 5)
        c.drawCentredString(bx + 7, gy - 2, num)
        c.drawCentredString(bx + bw - 7, gy - 2, num)

    # Professional Factory Title Block (Matching AutoCAD Reference)
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.1)
    c.rect(tb_x, tb_y, tb_w, tb_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(tb_x, tb_y + tb_h - 32, tb_w, 32, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont(f_bold, 8.5)
    scheme_code = f"{'STEEL' if 'Steel' in d['shaft_mat'] or 'حديد' in d['shaft_mat'] else 'CONC'} {int(d['sw']*10)}.{int(d['sd']*10)}.{int(d['cab_w']*10)}.{int(d['cab_d']*10)}"
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 13, "LIFT SCHEME NAME")
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 26, scheme_code)

    def tb_row(y_top, h_r, lbl, val, lbl2=None, val2=None):
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.6)
        c.line(tb_x, y_top - h_r, tb_x + tb_w, y_top - h_r)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont(f_bold, 6.5)
        c.drawString(tb_x + 6, y_top - 9, lbl)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bold, 8)
        c.drawString(tb_x + 6, y_top - 20, ar(str(val)) if any("\u0600" <= ch <= "\u06FF" for ch in str(val)) else str(val))
        if lbl2:
            mid = tb_x + tb_w / 2
            c.line(mid, y_top, mid, y_top - h_r)
            c.setFillColor(colors.HexColor("#475569"))
            c.setFont(f_bold, 6.5)
            c.drawString(mid + 6, y_top - 9, lbl2)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.setFont(f_bold, 8)
            c.drawString(mid + 6, y_top - 20, ar(str(val2)) if any("\u0600" <= ch <= "\u06FF" for ch in str(val2)) else str(val2))

    y_cur = tb_y + tb_h - 32
    tb_row(y_cur, 25, "CUSTOMER / PROJECT", d["client"][:26]); y_cur -= 25
    tb_row(y_cur, 25, "DATE", datetime.now().strftime("%d/%m/%Y"), "SHAFT", f"{int(d['sw']*10)} x {int(d['sd']*10)} mm"); y_cur -= 25
    tb_row(y_cur, 25, "ROPING / DRIVE", d["m_type"].split()[0], "DOOR OP", f"{int(d['door_op']*10)} mm"); y_cur -= 25
    tb_row(y_cur, 25, "DOOR TYPE", "CENTER" if "وسطي" in d["dtype"] else "TELESCOPIC", "DOORS", d["doors_cfg"].split()[-1]); y_cur -= 25
    tb_row(y_cur, 28, "CAR RAIL", f"{d['car_rail']} (16-75-90)", "CW RAIL", f"{d['cwt_rail']} (9-65-75)"); y_cur -= 28
    tb_row(y_cur, 25, "CAPACITY", f"{d['load']} KG ({d['prs']}P)", "SPEED", d["speed"]); y_cur -= 25
    tb_row(y_cur, 25, "OVER HEAD (OH)", f"{int(d['oh_cm']*10)} mm", "PIT DEPTH", f"{int(d['pit_cm']*10)} mm"); y_cur -= 25

    # Logo inside Title Block
    logo_p = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_p:
        c.drawImage(logo_p, tb_x + (tb_w - 95) / 2, tb_y + 48, width=95, height=62, preserveAspectRatio=True, mask='auto')
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.line(tb_x, tb_y + 44, tb_x + tb_w, tb_y + 44)
    c.line(tb_x + tb_w / 2, tb_y + 44, tb_x + tb_w / 2, tb_y + 18)
    c.line(tb_x, tb_y + 18, tb_x + tb_w, tb_y + 18)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont(f_bold, 6.5)
    c.drawString(tb_x + 6, tb_y + 34, "Approved by")
    c.drawString(tb_x + tb_w / 2 + 6, tb_y + 34, "Designed by: Eng. Bahaa")
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 8)
    c.drawCentredString(tb_x + tb_w / 2, tb_y + 6, "ELEVATION TECH • RIYADH KSA")

    # ==================== TRUE-SCALE AUTOCAD SHAFT PLAN ====================
    sc = min(235 / d["sw"], 235 / d["sd"])
    W, D = d["sw"] * sc, d["sd"] * sc
    cw_px, cd_px, dop_px = d["cab_w"] * sc, d["cab_d"] * sc, d["door_op"] * sc
    ox = bx + 14 + (cad_w - W) / 2
    oy = by + 14 + ((bh - 28) - D) / 2
    wt = 16
    is_steel = "Steel" in d["shaft_mat"] or "حديد" in d["shaft_mat"]
    is_tele = "تلسكوبي" in d["dtype"] or "Telescopic" in d["dtype"]
    is_90 = "90°" in d["doors_cfg"]
    is_180 = "180°" in d["doors_cfg"]
    is_rear = "خلف" in d["cw"]
    is_right = "يمين" in d["cw"]

    # 1. Concrete Walls with Architectural Triangle/Aggregate Hatching OR Steel Columns
    if is_steel:
        c.setStrokeColor(colors.HexColor("#1e3a8a"))
        c.setLineWidth(1.2)
        c.rect(ox - 5, oy - 5, W + 10, D + 10, fill=0, stroke=1)
        c.rect(ox, oy, W, D, fill=0, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        for sx_c in [ox - 13, ox + W]:
            for sy_c in [oy - 13, oy + D]:
                c.rect(sx_c, sy_c, 13, 13, fill=1, stroke=1)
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
            c.line(hx + 5, oy + D + wt - 4, hx - 2, oy + D + wt - 6)
        for hy in range(int(oy + 6), int(oy + D - 6), 14):
            c.line(ox - wt + 4, hy, ox - 4, hy + 5)
            c.line(ox + W + 4, hy, ox + W + wt - 4, hy + 5)
        c.restoreState()
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)

    # 2. Cabin + Car Sling Frame + Internal Red CW/CD Dimension Arrows
    cx = ox + (W - cw_px) / 2 + (-10 if is_right else (10 if not is_rear else 0))
    cy = oy + (D - cd_px) / 2 if is_180 else oy + 30
    ry = cy + cd_px / 2

    # Car Sling U-Frame Channels (Top/Bottom Beams)
    c.setFillColor(colors.HexColor("#e2e8f0"))
    c.setStrokeColor(colors.HexColor("#334155"))
    c.setLineWidth(0.9)
    c.rect(cx - 5, ry - 8, cw_px + 10, 16, fill=1, stroke=1)

    # Cabin Enclosure Double-Line Wall
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.5)
    c.rect(cx, cy, cw_px, cd_px, fill=1, stroke=1)
    c.setLineWidth(0.6)
    c.rect(cx + 4, cy + 4, cw_px - 8, cd_px - 8, fill=0, stroke=1)

    # Centerlines (Blue Dashed inside Shaft)
    c.saveState()
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(0.6)
    c.setDash(6, 3)
    c.line(cx + cw_px / 2, oy - 10, cx + cw_px / 2, oy + D + 10)
    c.line(ox - 10, ry, ox + W + 10, ry)
    c.restoreState()

    # Internal Red Cabin Dimensions (CW & CD just like AutoCAD drawing!)
    draw_dim_h(c, cx + 4, cx + cw_px - 4, cy + cd_px * 0.72, f"CW {int(d['cab_w']*10)}", f_bold, "#dc2626", above=True)
    draw_dim_v(c, cy + 4, cy + cd_px - 4, cx + cw_px * 0.76, f"CD {int(d['cab_d']*10)}", f_bold, "#dc2626", left=False)

    # 3. Car T-Rails + Wall Brackets + Anchor Plates
    rl_x, rr_x = cx - 9, cx + cw_px + 9
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.8)
    c.rect(ox, ry - 9, rl_x - ox - 4, 18, fill=1, stroke=1)
    c.rect(rr_x + 4, ry - 9, (ox + W) - (rr_x + 4), 18, fill=1, stroke=1)
    # T-Profiles
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(rl_x - 4, ry - 7, 3, 14, fill=1, stroke=0)
    c.rect(rl_x - 1, ry - 2, 7, 4, fill=1, stroke=0)
    c.rect(rr_x + 1, ry - 7, 3, 14, fill=1, stroke=0)
    c.rect(rr_x - 6, ry - 2, 7, 4, fill=1, stroke=0)

    # 4. Counterweight Assembly + T-Rails + Brackets + Left Dimension Chain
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
        # Left Dimension Chain (Top Clearance + CWT DBG + Bottom Clearance)
        lx_dim = ox - wt - 14
        draw_dim_v(c, cy2 + 4, oy + D, lx_dim, f"{int((oy+D-cy2-4)/sc*10)}", f_bold, "#0f172a", left=True)
        draw_dim_v(c, cy1 - 4, cy2 + 4, lx_dim, f"CW DBG {int(cwt_h/sc*10)}", f_bold, "#1e3a8a", left=True)
        draw_dim_v(c, oy, cy1 - 4, lx_dim, f"{int((cy1-4-oy)/sc*10)}", f_bold, "#0f172a", left=True)
    else:
        cwt_w = cw_px * 0.62
        cx1, cx2, cwt_y = ox + (W - cwt_w) / 2, ox + (W + cwt_w) / 2, oy + D - 22
        c.setFillColor(colors.HexColor("#94a3b8"))
        c.rect(cx1, cwt_y, cwt_w, 10, fill=1, stroke=1)
        
        # 5. Detailed Landing & Car Doors Assembly (Jambs, Sill, Leaves, Operator)
    def draw_cad_door(dx, dy, dw, top=False):
        y_ld = dy if top else dy - wt
        c.setFillColor(colors.HexColor("#475569"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(dx - 6, y_ld, 6, wt, fill=1, stroke=1)
        c.rect(dx + dw, y_ld, 6, wt, fill=1, stroke=1)
        c.setFillColor(colors.white)
        c.setStrokeColor(colors.HexColor("#059669"))
        c.setLineWidth(1.2)
        c.rect(dx, y_ld + 3, dw, wt - 6, fill=1, stroke=1)
        if is_tele:
            c.line(dx + dw * 0.5, y_ld + 4, dx + dw * 0.5, y_ld + wt - 4)
        else:
            c.line(dx + dw / 2, y_ld + 3, dx + dw / 2, y_ld + wt - 3)
        y_cd = (cy + cd_px) if top else (cy - 7)
        c.setFillColor(colors.HexColor("#bae6fd"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.rect(dx, y_cd, dw, 7, fill=1, stroke=1)

    sx_door = ox + (W - dop_px) / 2
    draw_cad_door(sx_door, oy, dop_px, top=False)
    if is_180:
        draw_cad_door(sx_door, oy + D, dop_px, top=True)

    # 6. Complete AutoCAD Dimension Chains (Doors, Jambs, Brackets, Shaft, DBG)
    jamb_l = int((d["sw"] - d["door_op"]) * 5)
    jamb_r = int(d["sw"] * 10 - d["door_op"] * 10 - jamb_l)
    brk_l_mm = int((rl_x - ox) / sc * 10)
    brk_r_mm = int((ox + W - rr_x) / sc * 10)
    draw_dim_h(c, ox, rl_x, ry + 16, f"BRK {brk_l_mm}", f_bold, "#475569", above=True)
    draw_dim_h(c, rr_x, ox + W, ry + 16, f"BRK {brk_r_mm}", f_bold, "#475569", above=True)
    draw_dim_h(c, rl_x, rr_x, oy + D + wt + 18, f"CAR DBG {int((d['cab_w']+18)*10)}", f_bold, "#1e3a8a", above=True)
    draw_dim_h(c, ox, sx_door, oy - wt - 14, f"{jamb_l}", f_bold, "#0f172a", above=False)
    draw_dim_h(c, sx_door, sx_door + dop_px, oy - wt - 14, f"OPENING {int(d['door_op']*10)}", f_bold, "#059669", above=False)
    draw_dim_h(c, sx_door + dop_px, ox + W, oy - wt - 14, f"{jamb_r}", f_bold, "#0f172a", above=False)
    draw_dim_h(c, ox, ox + W, oy - wt - 30, f"SHAFT WIDTH {int(d['sw']*10)}", f_bold, "#0284c7", above=False)
    draw_dim_v(c, oy, oy + D, ox + W + wt + 16, f"SHAFT DEPTH {int(d['sd']*10)}", f_bold, "#0284c7", left=False)
    
        
    c.showPage()

    # ==================== PAGE 3: ELEVATION SECTION & SIGNATURES ====================
    c.setPageSize(A4)
    draw_header_footer(c, w, h, f_reg, f_bold, 3, 3, "المقطع الرأسي للبئر واعتماد التقرير (Elevation Section A-A)")

    stops = d["stops"]
    sx, sw_3d = 185, 190
    y_pit_bot = 235
    pit_h = 52
    y_fl_g = y_pit_bot + pit_h
    fl_h = min(82, int(330 / max(1, stops - 1)))
    y_fl_top = y_fl_g + (stops - 1) * fl_h
    oh_h = 75
    y_top = y_fl_top + oh_h

    c.setFillColor(colors.HexColor("#f1f5f9"))
    c.setStrokeColor(colors.HexColor("#334155"))
    c.setLineWidth(1.8)
    c.rect(sx, y_pit_bot, sw_3d, y_top - y_pit_bot, fill=1, stroke=1)

    c.setFillColor(colors.HexColor("#fef2f2"))
    c.rect(sx + 1, y_pit_bot + 1, sw_3d - 2, pit_h, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#f59e0b"))
    c.rect(sx + sw_3d / 2 - 12, y_pit_bot + 2, 24, 18, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#991b1b"))
    c.setFont(f_bold, 8)
    c.drawCentredString(sx + sw_3d / 2, y_pit_bot + 26, "Buffers (Pit)")

    if "MR (" in d["m_type"]:
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.rect(sx - 20, y_top, sw_3d + 40, 46, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bold, 9)
        c.drawCentredString(sx + sw_3d / 2, y_top + 20, "Machine Room (MR)")
    else:
        c.setFillColor(colors.HexColor("#0f172a"))
        c.roundRect(sx + sw_3d - 42, y_top - 34, 30, 26, 4, fill=1, stroke=0)
        c.setFillColor(colors.HexColor("#0284c7"))
        c.setFont(f_bold, 8)
        c.drawRightString(sx + sw_3d - 46, y_top - 24, "GMR Machine")

    for i in range(stops):
        fy = y_fl_g + i * fl_h
        lbl = "G" if i == 0 else f"F{i}"
        c.setFillColor(colors.HexColor("#cbd5e1"))
        c.setStrokeColor(colors.HexColor("#475569"))
        c.rect(sx + sw_3d, fy - 6, 85, 8, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#bae6fd"))
        c.rect(sx + sw_3d - 6, fy + 2, 8, 46, fill=1, stroke=1)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bold, 8.5)
        c.drawCentredString(sx + sw_3d + 44, fy + 12, ar(f"الدور {lbl}"))

        if is_180:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.rect(sx - 85, fy - 6, 85, 8, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#bbf7d0"))
            c.setStrokeColor(colors.HexColor("#059669"))
            c.rect(sx - 2, fy + 2, 8, 46, fill=1, stroke=1)
            c.setFillColor(colors.HexColor("#059669"))
            c.setFont(f_bold, 8)
            c.drawCentredString(sx - 44, fy + 12, ar(f"باب مقابل {lbl}"))

    cab_3d_w, cab_3d_h = 96, 56
    cab_3d_x = sx + (sw_3d - cab_3d_w) / 2
    cab_3d_y = y_fl_top + 4
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.roundRect(cab_3d_x, cab_3d_y, cab_3d_w, cab_3d_h, 4, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont(f_bold, 9)
    c.drawCentredString(cab_3d_x + cab_3d_w / 2, cab_3d_y + 32, f"{d['load']} KG")
    c.setFont(f_reg, 8)
    c.drawCentredString(cab_3d_x + cab_3d_w / 2, cab_3d_y + 18, f"{d['cab_w']}x{d['cab_d']} cm")

    dim_x = sx - 102 if is_180 else sx - 24
    draw_dim_v(c, y_pit_bot, y_fl_g, dim_x, f"Pit = {d['pit_cm']} cm", f_bold, "#dc2626", left=True)
    draw_dim_v(c, y_fl_g, y_fl_top, dim_x, f"Travel ({stops} Stops)", f_bold, "#0f172a", left=True)
    draw_dim_v(c, y_fl_top, y_top, dim_x, f"OH = {d['oh_cm']} cm", f_bold, "#0284c7", left=True)
    draw_dim_h(c, sx, sx + sw_3d, y_pit_bot - 18, f"Shaft Width = {d['sw']} cm", f_bold, "#0f172a", above=False)

    sig_rows = [
        [ar("اعتماد العميل / الاستشاري"), ar("إعداد واعتماد مهندس التصميم")],
        [ar(f"الاسم: {d['client']}"), ar("المهندس: م. بهاء منصور — Elevation Tech")],
        [ar("التوقيع والختم: _______"), ar("التوقيع والختم: _________")],
    ]
    sig_tbl = Table(sig_rows, colWidths=[269, 269], rowHeights=[26, 26, 36])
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
    sig_tbl.drawOn(c, 28, 62)

    c.save()
    buf.seek(0)
    return buf
