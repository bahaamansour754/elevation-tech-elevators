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
    # Sleek Architectural Header
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(24, h - 74, w - 48, 54, fill=1, stroke=0)
    c.setFillColor(colors.HexColor("#0284c7"))
    c.rect(24, h - 77, w - 48, 3, fill=1, stroke=0)

    logo_path = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_path:
        c.setFillColor(colors.white)
        c.roundRect(w - 86, h - 69, 54, 44, 5, fill=1, stroke=0)
        c.drawImage(logo_path, w - 83, h - 66, width=48, height=38, preserveAspectRatio=True, mask='auto')

    rx = w - 96 if logo_path else w - 34
    c.setFillColor(colors.white)
    c.setFont(f_bold, 13)
    c.drawRightString(rx, h - 41, ar("شركة Elevation Tech لهندسة وتركيبات المصاعد"))
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.setFont(f_reg, 9)
    c.drawRightString(rx, h - 58, ar(f"{doc_title} | كود البناء السعودي SBC 1101 & EN 81-20"))

    c.setFillColor(colors.HexColor("#e0f2fe"))
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(34, h - 41, "ELEVATION TECH • KSA")
    c.setFont("Helvetica", 8)
    c.drawString(34, h - 57, f"Issue Date: {datetime.now().strftime('%Y-%m-%d')}")

    # Clean Text-Only Diagonal Watermark (No Logo Image!)
    c.saveState()
    c.translate(w / 2, h / 2)
    c.rotate(32)
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setFillAlpha(0.22)
    c.setFont("Helvetica-Bold", 46)
    c.drawCentredString(0, 0, "ELEVATION TECH")
    c.restoreState()

    # Clean Footer
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(0.9)
    c.line(24, 34, w - 24, 34)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont(f_reg, 8)
    c.drawRightString(w - 24, 21, ar("Elevation Tech للمصاعد • الرياض، المملكة العربية السعودية • معتمد وفق SBC 1101"))
    c.setFont("Helvetica-Bold", 8)
    c.drawString(24, 21, f"Page {page_num} of {total_pages}")

def draw_dim_h(c, x1, x2, y, text, col="#0f172a", above=True, fs=6.8):
    c.saveState()
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.65)
    c.line(x1, y, x2, y)
    c.line(x1, y - 3.5, x1, y + 3.5)
    c.line(x2, y - 3.5, x2, y + 3.5)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString((x1 + x2) / 2, y + (4 if above else -8.5), str(text))
    c.restoreState()

def draw_dim_v(c, y1, y2, x, text, col="#0f172a", left=True, fs=6.8):
    c.saveState()
    c.setStrokeColor(colors.HexColor(col))
    c.setFillColor(colors.HexColor(col))
    c.setLineWidth(0.65)
    c.line(x, y1, x, y2)
    c.line(x - 3.5, y1, x + 3.5, y1)
    c.line(x - 3.5, y2, x + 3.5, y2)
    c.translate(x + (-5 if left else 8.5), (y1 + y2) / 2)
    c.rotate(90)
    c.setFont("Helvetica-Bold", fs)
    c.drawCentredString(0, 0, str(text))
    c.restoreState()

def build_shop_drawing_pdf(d):
    buf = io.BytesIO()
    f_reg, f_bold = register_arabic_font()
    c = canvas.Canvas(buf, pagesize=A4)
    w, h = A4

    # ==================== PAGE 1: COVER & TECHNICAL SPECS ====================
    draw_header_footer(c, w, h, f_reg, f_bold, 1, 3, "التقرير الهندسي والمواصفات الفنية المعتمدة")

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(1.1)
    c.roundRect(24, h - 144, w - 48, 56, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 10.5)
    c.drawRightString(w - 36, h - 106, ar(f"العميل / المشروع: {d['client']}"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 9.5)
    c.drawRightString(w - 36, h - 124, ar(f"الموقع: {d['location']}"))
    c.drawString(36, h - 106, ar(f"هيكل البئر: {d['shaft_mat']}"))
    c.setFont("Helvetica-Bold", 9)
    c.drawString(36, h - 124, f"Doc Ref: ET-{datetime.now().strftime('%Y%m%d')}")

    c.setFillColor(colors.HexColor("#1e293b"))
    c.setFont(f_reg, 9.5)
    c.drawRightString(w - 24, h - 165, ar("تتشرف شركة Elevation Tech بتقديم جدول المواصفات الفنية والمخطط التنفيذي المعتمد للمصعد،"))
    c.drawRightString(w - 24, h - 180, ar("والمصمم هندسياً طبقاً لاشتراطات كود البناء السعودي (SBC 1101) والكود الأوروبي (EN 81-20):"))

    rows = [
        [ar("القيمة المعتمدة"), ar("البند الهندسي"), ar("القيمة المعتمدة"), ar("البند الهندسي")],
        [ar(f"{d['cab_w']} × {d['cab_d']} سم"), ar("أبعاد الكابينة الصافية"), ar(f"{d['sw']} × {d['sd']} سم"), ar("أبعاد البئر الصافية")],
        [ar(f"{d['stops']} وقفات | {d['speed']}"), ar("عدد الوقفات والسرعة"), ar(f"{d['load']} كجم ({d['prs']} أشخاص)"), ar("الحمولة والسعة")],
        [ar(f"{d['dtype']} ({d['door_op']} سم)"), ar("نوع وفتحة الباب"), ar(d['m_type']), ar("نظام الجر والماكينة")],
        [ar(f"{d['pit_cm']} سم / {d['oh_cm']} سم"), ar("الحفرة (Pit) / العلوي (OH)"), ar(f"{d['car_rail']} / {d['cwt_rail']}"), ar("سكك الكابينة / الثقل")],
        [ar(d['cw']), ar("موقع ثقل الموازنة"), ar(d['doors_cfg']), ar("توزيع الأبواب")],
        [ar(f"R1 ≈ {d['r1_kn']} kN | R2 ≈ {d['r2_kn']} kN"), ar("أحمال ردود الأفعال بالحفرة"), ar("3 Phase - 380V / 60Hz"), ar("التغذية الكهربائية")],
    ]
    tbl = Table(rows, colWidths=[152, 121, 152, 121], rowHeights=28)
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
    tbl.drawOn(c, 24, h - 405)

    c.setFillColor(colors.HexColor("#eff6ff"))
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.roundRect(24, 64, w - 48, 112, 6, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 10)
    c.drawRightString(w - 36, 160, ar("اشتراطات الأعمال المدنية والكهربائية قبل التركيب (Civil & MEP Requirements):"))
    c.setFillColor(colors.HexColor("#0f172a"))
    c.setFont(f_reg, 9)
    notes = [
        "1. يجب أن يكون البئر خالياً تماماً من أي مواسير مياه أو صرف صحي أو تمديدات غير خاصة بالمصعد.",
        "2. تنفيذ عزل مائي كامل للحفرة (Pit) مع توفير سلم صيانة قياسي وإضاءة داخلية في البئر.",
        "3. توفير قاطع كهربائي رئيسي 3 فاز (380V/60Hz) مع خط تأريض مستقل (Earthing < 2 Ohm).",
        "4. الالتزام بالشاقولية التامة لجدران البئر بحد أقصى انحراف لا يتجاوز ±15 مم لكامل الارتفاع."
    ]
    for idx, n in enumerate(notes):
        c.drawRightString(w - 36, 141 - idx * 17, ar(n))

    c.showPage()

    # ==================== PAGE 2: FULL AUTOCAD WORKSHOP DRAWING ====================
    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    draw_header_footer(c, lw, lh, f_reg, f_bold, 2, 3, "المسقط الأفقي التنفيذي للبئر (AutoCAD Workshop Drawing)")

    bx, by, bw, bh = 24, 44, lw - 48, lh - 126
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

    # Factory Title Block (Explicit Helvetica-Bold Labels!)
    c.setFillColor(colors.white)
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.1)
    c.rect(tb_x, tb_y, tb_w, tb_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(tb_x, tb_y + tb_h - 32, tb_w, 32, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont("Helvetica-Bold", 8)
    scheme_code = f"{'STEEL' if 'Steel' in d['shaft_mat'] or 'حديد' in d['shaft_mat'] else 'CONC'} {int(d['sw']*10)}.{int(d['sd']*10)}.{int(d['cab_w']*10)}.{int(d['cab_d']*10)}"
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 13, "LIFT SCHEME NAME")
    c.setFillColor(colors.HexColor("#bae6fd"))
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 26, scheme_code)

    def tb_row(y_top, h_r, lbl, val, lbl2=None, val2=None):
        c.setStrokeColor(colors.HexColor("#64748b"))
        c.setLineWidth(0.6)
        c.line(tb_x, y_top - h_r, tb_x + tb_w, y_top - h_r)
        c.setFillColor(colors.HexColor("#475569"))
        c.setFont("Helvetica-Bold", 6.5)
        c.drawString(tb_x + 6, y_top - 9, lbl)
        c.setFillColor(colors.HexColor("#0f172a"))
        has_ar1 = any("\u0600" <= ch <= "\u06FF" for ch in str(val))
        c.setFont(f_bold if has_ar1 else "Helvetica-Bold", 7.8)
        c.drawString(tb_x + 6, y_top - 20, ar(str(val)) if has_ar1 else str(val))
        if lbl2:
            mid = tb_x + tb_w / 2
            c.line(mid, y_top, mid, y_top - h_r)
            c.setFillColor(colors.HexColor("#475569"))
            c.setFont("Helvetica-Bold", 6.5)
            c.drawString(mid + 6, y_top - 9, lbl2)
            c.setFillColor(colors.HexColor("#0f172a"))
            has_ar2 = any("\u0600" <= ch <= "\u06FF" for ch in str(val2))
            c.setFont(f_bold if has_ar2 else "Helvetica-Bold", 7.8)
            c.drawString(mid + 6, y_top - 20, ar(str(val2)) if has_ar2 else str(val2))

    y_cur = tb_y + tb_h - 32
    tb_row(y_cur, 25, "CUSTOMER / PROJECT", d["client"][:26]); y_cur -= 25
    tb_row(y_cur, 25, "DATE", datetime.now().strftime("%d/%m/%Y"), "SHAFT (mm)", f"{int(d['sw']*10)} x {int(d['sd']*10)}"); y_cur -= 25
    tb_row(y_cur, 25, "ROPING / DRIVE", d["m_type"].split()[0], "DOOR OP", f"{int(d['door_op']*10)} mm"); y_cur -= 25
    tb_row(y_cur, 25, "DOOR TYPE", "CENTER" if "وسطي" in d["dtype"] else "TELESCOPIC", "DOORS", d["doors_cfg"].split()[-1]); y_cur -= 25
    tb_row(y_cur, 27, "CAR RAIL", f"{d['car_rail']} (16-75-90)", "CW RAIL", f"{d['cwt_rail']} (9-65-75)"); y_cur -= 27
    tb_row(y_cur, 25, "CAPACITY", f"{d['load']} KG ({d['prs']}P)", "SPEED / STOPS", f"{d['speed']} | {d['stops']}F"); y_cur -= 25
    tb_row(y_cur, 25, "OVER HEAD (OH)", f"{int(d['oh_cm']*10)} mm", "PIT DEPTH", f"{int(d['pit_cm']*10)} mm")

    logo_p = "elevation logo.jpeg" if os.path.exists("elevation logo.jpeg") else ("logo.png" if os.path.exists("logo.png") else None)
    if logo_p:
        c.drawImage(logo_p, tb_x + (tb_w - 85) / 2, tb_y + 46, width=85, height=56, preserveAspectRatio=True, mask='auto')
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.line(tb_x, tb_y + 42, tb_x + tb_w, tb_y + 42)
    c.line(tb_x + tb_w / 2, tb_y + 42, tb_x + tb_w / 2, tb_y + 17)
    c.line(tb_x, tb_y + 17, tb_x + tb_w, tb_y + 17)
    c.setFillColor(colors.HexColor("#475569"))
    c.setFont("Helvetica-Bold", 6.5)
    c.drawString(tb_x + 6, tb_y + 32, "Approved by")
    c.drawString(tb_x + tb_w / 2 + 6, tb_y + 32, "Designed by: Eng. Bahaa")
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont("Helvetica-Bold", 7.8)
    c.drawCentredString(tb_x + tb_w / 2, tb_y + 6, "ELEVATION TECH • RIYADH KSA")

    # TRUE-SCALE AUTOCAD PLAN + FULL DIMENSIONS
    sc = min(215 / d["sw"], 215 / d["sd"])
    W, D = d["sw"] * sc, d["sd"] * sc
    cw_px, cd_px, dop_px = d["cab_w"] * sc, d["cab_d"] * sc, d["door_op"] * sc
    ox = bx + 14 + (cad_w - W) / 2 + 8
    oy = by + 14 + ((bh - 28) - D) / 2 + 12
    wt = 15
    is_steel = "Steel" in d["shaft_mat"] or "حديد" in d["shaft_mat"]
    is_180 = "180°" in d["doors_cfg"]
    is_rear = "خلف" in d["cw"]
    is_right = "يمين" in d["cw"]

    if is_steel:
        c.setStrokeColor(colors.HexColor("#1e3a8a"))
        c.setLineWidth(1.2)
        c.rect(ox - 5, oy - 5, W + 10, D + 10, fill=0, stroke=1)
        c.rect(ox, oy, W, D, fill=0, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        for sx_c in [ox - 12, ox + W]:
            for sy_c in [oy - 12, oy + D]:
                c.rect(sx_c, sy_c, 12, 12, fill=1, stroke=1)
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
            c.line(hx, oy + D + 4, hx + 5, oy + D + wt - 4)
        for hy in range(int(oy + 6), int(oy + D - 6), 14):
            c.line(ox - wt + 4, hy, ox - 4, hy + 5)
            c.line(ox + W + 4, hy, ox + W + wt - 4, hy + 5)
        c.restoreState()
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)

    cx = ox + (W - cw_px) / 2 + (-10 if is_right else (10 if not is_rear else 0))
    cy = oy + (D - cd_px) / 2 if is_180 else oy + 28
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

    draw_dim_h(c, ox, rl_x, ry + 15, f"{int((rl_x-ox)/sc*10)}", "#475569", above=True, fs=6)
    draw_dim_h(c, rr_x, ox + W, ry + 15, f"{int((ox+W-rr_x)/sc*10)}", "#475569", above=True, fs=6)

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
        c.line(dx + dw / 2, y_ld + 3, dx + dw / 2, y_ld + wt - 3)
        y_cd = (cy + cd_px) if top else (cy - 7)
        c.setFillColor(colors.HexColor("#bae6fd"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.rect(dx, y_cd, dw, 7, fill=1, stroke=1)

    sx_door = ox + (W - dop_px) / 2
    draw_cad_door(sx_door, oy, dop_px, top=False)
    if is_180:
        draw_cad_door(sx_door, oy + D, dop_px, top=True)

    jamb_l = int((d["sw"] - d["door_op"]) * 5)
    jamb_r = int(d["sw"] * 10 - d["door_op"] * 10 - jamb_l)
    draw_dim_h(c, rl_x, rr_x, oy + D + wt + 16, f"CAR DBG {int((d['cab_w']+18)*10)}", "#1e3a8a", above=True)
    draw_dim_h(c, ox, sx_door, oy - wt - 13, f"{jamb_l}", "#0f172a", above=False)
    draw_dim_h(c, sx_door, sx_door + dop_px, oy - wt - 13, f"OP {int(d['door_op']*10)}", "#059669", above=False)
    draw_dim_h(c, sx_door + dop_px, ox + W, oy - wt - 13, f"{jamb_r}", "#0f172a", above=False)
    draw_dim_h(c, ox, ox + W, oy - wt - 28, f"SHAFT WIDTH {int(d['sw']*10)} mm", "#0284c7", above=False)

    rx1, rx2 = ox + W + wt + 12, ox + W + wt + 28
    draw_dim_v(c, oy, cy, rx1, f"{int((cy-oy)/sc*10)}", "#475569", left=False, fs=6)
    draw_dim_v(c, cy, cy + cd_px, rx1, f"CD {int(d['cab_d']*10)}", "#0f172a", left=False, fs=6)
    draw_dim_v(c, cy + cd_px, oy + D, rx1, f"{int((oy+D-cy-cd_px)/sc*10)}", "#475569", left=False, fs=6)
    draw_dim_v(c, oy, oy + D, rx2, f"SHAFT DEPTH {int(d['sd']*10)} mm", "#0284c7", left=False)

    c.showPage()
    c.save()
    buf.seek(0)
    return buf
    
