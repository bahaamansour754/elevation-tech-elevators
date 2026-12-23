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
