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
    for path in ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", "DejaVuSans.ttf"]:
        if os.path.exists(path):
            pdfmetrics.registerFont(TTFont("ArFont", path))
            pdfmetrics.registerFont(TTFont("ArFontBold", path))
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

    # ==================== PAGE 2: LANDSCAPE CAD SHOP DRAWING ====================
    lw, lh = landscape(A4)
    c.setPageSize((lw, lh))
    draw_header_footer(c, lw, lh, f_reg, f_bold, 2, 3, "المسقط الأفقي التنفيذي للبئر (Shaft Plan - CAD)")

    # Outer CAD Border
    c.setStrokeColor(colors.HexColor("#1e3a8a"))
    c.setLineWidth(1.5)
    c.rect(24, 48, lw - 48, lh - 128)

    # Title Block (Right Side)
    tb_x, tb_y, tb_w, tb_h = lw - 244, 48, 220, lh - 128
    c.setFillColor(colors.HexColor("#f8fafc"))
    c.rect(tb_x, tb_y, tb_w, tb_h, fill=1, stroke=1)
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.rect(tb_x, tb_y + tb_h - 32, tb_w, 32, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.setFont(f_bold, 10)
    c.drawCentredString(tb_x + tb_w / 2, tb_y + tb_h - 20, "ELEVATION TECH — CAD SHEET")

    tb_items = [
        ("PROJECT", d["client"][:26]),
        ("SHAFT SIZE", f"{int(d['sw']*10)} x {int(d['sd']*10)} mm"),
        ("CABIN SIZE", f"{int(d['cab_w']*10)} x {int(d['cab_d']*10)} mm"),
        ("CAPACITY", f"{d['load']} KG ({d['prs']} Persons)"),
        ("SPEED / STOPS", f"{d['speed']} | {d['stops']} Stops"),
        ("ROPING", d["m_type"].split()[0]),
        ("DOOR TYPE", f"{d['door_op']*10} mm ({d['doors_cfg'].split()[0]})"),
        ("CAR / CW RAILS", f"{d['car_rail']} / {d['cwt_rail']}"),
        ("PIT / OVERHEAD", f"{int(d['pit_cm']*10)} / {int(d['oh_cm']*10)} mm"),
        ("STANDARD", "SBC 1101 / EN 81-20"),
    ]
    for i, (k, v) in enumerate(tb_items):
        yy = tb_y + tb_h - 58 - i * 32
        c.setStrokeColor(colors.HexColor("#cbd5e1"))
        c.line(tb_x, yy - 8, tb_x + tb_w, yy - 8)
        c.setFillColor(colors.HexColor("#64748b"))
        c.setFont(f_bold, 7)
        c.drawString(tb_x + 10, yy + 7, k)
        c.setFillColor(colors.HexColor("#0f172a"))
        c.setFont(f_bold, 8.5)
        c.drawString(tb_x + 10, yy - 4, ar(v) if any("\u0600" <= ch <= "\u06FF" for ch in v) else v)

    
    [6:51 م, 2026/12/23] Bahaa Mansour: c.rect(ox - wt, oy - wt, W + wt * 2, D + wt * 2, fill=1, stroke=1)
    c.setFillColor(colors.white)
    c.rect(ox, oy, W, D, fill=1, stroke=1)

    is_90 = "90°" in d["doors_cfg"]
    is_180 = "180°" in d["doors_cfg"]
    is_rear = "خلف" in d["cw"]
    is_right = "يمين" in d["cw"]

    cx = ox + (W - cw_px) / 2 + (-8 if is_right else (8 if not is_rear else 0))
    cy = oy + (D - cd_px) / 2 if is_180 else oy + 26
    ry = cy + cd_px / 2

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.5)
    c.rect(cx, cy, cw_px, cd_px, fill=1, stroke=1)
    c.setStrokeColor(colors.HexColor("#64748b"))
    c.setLineWidth(0.6)
    c.rect(cx + 3, cy + 3, cw_px - 6, cd_px - 6, fill=0, stroke=1)

    c.setFillCo…
[6:54 م, 2026/12/23] Bahaa Mansour: import streamlit as st
import base64, os
from datetime import datetime
from pdf_engine import build_shop_drawing_pdf

st.set_page_config(page_title="Elevation Tech | منصة هندسة المصاعد", page_icon="🛗", layout="wide")

def img_b64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

logo_data = img_b64("elevation logo.jpeg") or img_b64("logo.png")
bg_data = img_b64("bg_elevators.jpg") or img_b64("bg_elevators.png")

st.markdown("""
<style>
@import url('https://googleapis.com');
html, body, [class*='css'] { font-family: 'Cairo', sans-serif; direction: rtl; text-align: right; }
div.stButton > button, div.stDownloadButton > button {
    background: linear-gradient(90deg, #1e…
[6:58 م, 2026/12/23] Bahaa Mansour: [ar(f"{d['dtype']} ({d['door_op']} سم)"), ar("نوع وفتحة الباب"), ar(d['m_type']), ar("نظام الجر والماكينة")],
[7:15 م, 2026/12/23] Bahaa Mansour: # ==================== TRUE-SCALE MECHANICAL CAD SHOP DRAWING ====================
    area_w, area_h = tb_x - 36, lh - 144
    sc = min(255 / d["sw"], 255 / d["sd"])
    W, D = d["sw"] * sc, d["sd"] * sc
    cw_px, cd_px, dop_px = d["cab_w"] * sc, d["cab_d"] * sc, d["door_op"] * sc
    ox = 24 + (area_w - W) / 2
    oy = 58 + (area_h - D) / 2
    wt = 15
    is_steel = "Steel" in d["shaft_mat"] or "حديد" in d["shaft_mat"]
    is_tele = "تلسكوبي" in d["dtype"] or "Telescopic" in d["dtype"]
    is_90 = "90°" in d["doors_cfg"]
    is_180 = "180°" in d["doors_cfg"]
    is_rear = "خلف" in d["cw"]
    is_right = "يمين" in d["cw"]

    # 1. Shaft Structure (Concrete Hatching OR Steel Columns)
    if is_steel:
        c.setStrokeColor(colors.HexColor("#334155"))
        c.setLineWidth(1.2)
        c.rect(ox - 4, oy - 4, W + 8, D + 8, fill=0, stroke=1)
        c.rect(ox, oy, W, D, fill=0, stroke=1)
        c.setFillColor(colors.HexColor("#1e3a8a"))
        for col_x in [ox - 12, ox + W]:
            for col_y in [oy - 12, oy + D]:
                c.rect(col_x, col_y, 12, 12, fill=1, stroke=1)
        c.setFont(f_bold, 6.5)
        c.drawString(ox - 12, oy + D + 15, "STEEL TOWER (SHS COLUMNS)")
    else:
        c.setFillColor(colors.HexColor("#e2e8f0"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1.4)
        c.rect(ox - wt, oy - wt, W + wt * 2, D + wt * 2, fill=1, stroke=1)
        # Architectural Concrete Hatch Lines
        c.saveState()
        c.setStrokeColor(colors.HexColor("#94a3b8"))
        c.setLineWidth(0.5)
        for hx in range(int(ox - wt), int(ox + W + wt), 10):
            c.line(hx, oy - wt, hx + 6, oy)
            c.line(hx, oy + D, hx + 6, oy + D + wt)
        c.restoreState()
        c.setFillColor(colors.white)
        c.rect(ox, oy, W, D, fill=1, stroke=1)

    # Centerlines (Short & Clean inside shaft only)
    c.saveState()
    c.setStrokeColor(colors.HexColor("#0284c7"))
    c.setLineWidth(0.5)
    c.setDash(5, 3)
    c.line(ox + W / 2, oy - 8, ox + W / 2, oy + D + 8)
    c.restoreState()

    # 2. Cabin Position & Structure
    cx = ox + (W - cw_px) / 2 + (-9 if is_right else (9 if not is_rear else 0))
    cy = oy + (D - cd_px) / 2 if is_180 else oy + 28
    ry = cy + cd_px / 2

    c.setFillColor(colors.HexColor("#f8fafc"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(1.6)
    c.rect(cx, cy, cw_px, cd_px, fill=1, stroke=1)
    c.setStrokeColor(colors.HexColor("#475569"))
    c.setLineWidth(0.6)
    c.rect(cx + 3.5, cy + 3.5, cw_px - 7, cd_px - 7, fill=0, stroke=1)

    # Cabin Labels
    c.setFillColor(colors.HexColor("#dc2626"))
    c.setFont(f_bold, 8.5)
    c.drawCentredString(cx + cw_px / 2, cy + cd_px / 2 + 5, f"CABIN: {int(d['cab_w']*10)} x {int(d['cab_d']*10)} mm")
    c.setFillColor(colors.HexColor("#1e3a8a"))
    c.setFont(f_bold, 7.5)
    c.drawCentredString(cx + cw_px / 2, cy + cd_px / 2 - 7, f"{d['load']} KG ({d['prs']} Persons) | {d['speed']}")

    # 3. Car T-Rails & Wall Brackets (Detailed CAD Profile)
    rl_x, rr_x = cx - 8, cx + cw_px + 8
    c.setFillColor(colors.HexColor("#cbd5e1"))
    c.setStrokeColor(colors.HexColor("#0f172a"))
    c.setLineWidth(0.8)
    # Left & Right Wall Brackets
    c.rect(ox, ry - 7, rl_x - ox - 4, 14, fill=1, stroke=1)
    c.rect(rr_x + 4, ry - 7, (ox + W) - (rr_x + 4), 14, fill=1, stroke=1)
    # True T-Rail Sections (Left & Right)
    c.setFillColor(colors.HexColor("#0f172a"))
    c.rect(rl_x - 4, ry - 6, 3, 12, fill=1, stroke=0)
    c.rect(rl_x - 1, ry - 1.5, 6, 3, fill=1, stroke=0)
    c.rect(rr_x + 1, ry - 6, 3, 12, fill=1, stroke=0)
    c.rect(rr_x - 5, ry - 1.5, 6, 3, fill=1, stroke=0)

    # 4. Counterweight Frame + T-Rails + Brackets
    if not is_rear:
        cwt_x = (ox + W - 22) if is_right else (ox + 12)
        cwt_h = cd_px * 0.68
        cy1, cy2 = ry - cwt_h / 2, ry + cwt_h / 2
        c.setFillColor(colors.HexColor("#64748b"))
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.rect(cwt_x, cy1, 10, cwt_h, fill=1, stroke=1)
        # CWT T-Rails & Brackets
        wx = (ox + W) if is_right else ox
        for ty in [cy1 - 3, cy2 + 3]:
            c.setFillColor(colors.HexColor("#cbd5e1"))
            c.line(wx, ty, cwt_x + 5, ty)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.rect(cwt_x + 2, ty - 2, 6, 4, fill=1, stroke=0)
        draw_dim_v(c, cy1 - 3, cy2 + 3, ox - wt - 12, f"CWT DBG={int(cwt_h/sc*10)}", f_bold, "#475569", left=True)
    else:
        cwt_w = cw_px * 0.62
        cx1, cx2, cwt_y = ox + (W - cwt_w) / 2, ox + (W + cwt_w) / 2, oy + D - 20
        c.setFillColor(colors.HexColor("#64748b"))
        c.rect(cx1, cwt_y, cwt_w, 10, fill=1, stroke=1)
        for tx_r in [cx1 - 3, cx2 + 3]:
            c.line(tx_r, oy + D, tx_r, cwt_y + 5)
            c.setFillColor(colors.HexColor("#0f172a"))
            c.rect(tx_r - 2, cwt_y + 2, 4, 6, fill=1, stroke=0)

    # 5. Landing Door + Car Door + 30mm Running Clearance + Door Leaves
    def draw_door_assembly(dx, dy, dw, is_top=False):
        sgn = 1 if is_top else -1
        # Landing Door Sill & Leaves
        c.setFillColor(colors.white)
        c.setStrokeColor(colors.HexColor("#059669"))
        c.setLineWidth(1.3)
        y_ld = dy if is_top else dy - wt
        c.rect(dx, y_ld, dw, wt, fill=1, stroke=1)
        # Car Door Operator & Leaves (with 30mm clearance gap)
        y_cd = (cy + cd_px) if is_top else (cy - 6)
        c.setFillColor(colors.HexColor("#bae6fd"))
        c.setStrokeColor(colors.HexColor("#0284c7"))
        c.rect(dx, y_cd, dw, 6, fill=1, stroke=1)
        # Door Panels Split (Center vs Telescopic)
        c.setStrokeColor(colors.HexColor("#0f172a"))
        c.setLineWidth(1)
        if is_tele:
            c.line(dx + dw * 0.5, y_ld + 3, dx + dw * 0.5, y_ld + wt - 3)
            c.drawCentredString(dx + dw / 2, y_ld + (wt + 4 if is_top else -9), f"TELESCOPIC OP={int(d['door_op']*10)}mm")
        else:
            c.line(dx + dw / 2, y_ld, dx + dw / 2, y_ld + wt)
            c.drawCentredString(dx + dw / 2, y_ld + (wt + 4 if is_top else -9), f"CENTER OP={int(d['door_op']*10)}mm")

    sx_door = ox + (W - dop_px) / 2
    draw_door_assembly(sx_door, oy, dop_px, is_top=False)
    if is_180:
        draw_door_assembly(sx_door, oy + D, dop_px, is_top=True)

    # 6. Complete External Dimension Chains (No overlap!)
    jamb_l = int((d["sw"] - d["door_op"]) * 5)
    jamb_r = int(d["sw"] * 10 - d["door_op"] * 10 - jamb_l)
    draw_dim_h(c, rl_x, rr_x, oy + D + wt + 22, f"CAR DBG = {int((d['cab_w']+16)*10)} mm", f_bold, "#1e3a8a", above=True)
    draw_dim_h(c, ox, sx_door, oy - wt - 18, f"{jamb_l}", f_bold, "#0f172a", above=False)
    draw_dim_h(c, sx_door, sx_door + dop_px, oy - wt - 18, f"OP {int(d['door_op']*10)}", f_bold, "#059669", above=False)
    draw_dim_h(c, sx_door + dop_px, ox + W, oy - wt - 18, f"{jamb_r}", f_bold, "#0f172a", above=False)
    draw_dim_h(c, ox, ox + W, oy - wt - 34, f"TOTAL SHAFT WIDTH = {int(d['sw']*10)} mm", f_bold, "#0284c7", above=False)
    draw_dim_v(c, oy, oy + D, ox + W + wt + 16, f"TOTAL SHAFT DEPTH = {int(d['sd']*10)} mm", f_bold, "#0284c7", left=False)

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
