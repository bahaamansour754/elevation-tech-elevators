import streamlit as st
import fitz
from engineering_solver import solve_elevator_design
from cad_core import render_cad_sheet_pdf, render_cad_sheet_dxf

st.set_page_config(
    page_title="إيليفيشن تك للمصاعد | اختبار النواة الهندسية CAD",
    page_icon="🏗️",
    layout="wide",
)

st.markdown("""
<style>
@import url('https://googleapis.com');
html, body, [class*="css"] { font-family: 'Cairo', sans-serif; direction: rtl; text-align: right; }
.top-bar { background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%); color: white; padding: 14px 22px; border-radius: 12px; margin-bottom: 14px; }
.top-bar h2 { margin: 0; font-size: 1.35rem; color: #ffffff; }
.kpi-card { background: #ffffff; border: 1px solid #cbd5e1; border-radius: 10px; padding: 10px 14px; text-align: center; }
.kpi-title { font-size: 0.8rem; color: #475569; margin-bottom: 2px; }
.kpi-val { font-size: 1.05rem; font-weight: 800; color: #0f172a; direction: ltr; }
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="top-bar">
  <h2>🏗️ شركة إيليفيشن تك للمصاعد — اختبار النواة الهندسية التنفيذية (CAD Core)</h2>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("📋 بيانات اللوحة")
    client = st.text_input("العميل", value="شركة التطوير العقاري")
    project = st.text_input("المشروع", value="الرياض - حي الملقا")
    ref_no = st.text_input("رقم المرجع", value="ET-2026-01")
    c_r1, c_r2 = st.columns(2)
    rev = c_r1.selectbox("المراجعة", ["REV.0", "REV.1", "REV.2", "IFC"])
    status_tag = c_r2.selectbox("الحالة", ["FOR APPROVAL", "FOR CONSTRUCTION"])

    st.divider()
    st.header("🧱 مقاسات البئر والكابينة")
    shaft_mat = st.selectbox("نوع البئر", ["Concrete (خرسانة مسلحة)", "Steel Structure (هيكل حديدي)"])
    c_s1, c_s2 = st.columns(2)
    shaft_w = c_s1.number_input("عرض البئر (mm)", 1100, 5000, 1800, 10)
    shaft_d = c_s2.number_input("عمق البئر (mm)", 1100, 5000, 2000, 10)

    car_mode = st.radio("تحديد الكابينة", ["تلقائي", "يدوي محدد"], horizontal=True)
    if car_mode == "يدوي محدد":
        c_c1, c_c2 = st.columns(2)
        car_w = c_c1.number_input("عرض الكابينة", 700, 3000, 1180, 10)
        car_d = c_c2.number_input("عمق الكابينة", 800, 3000, 1410, 10)
    else:
        car_w, car_d = 0, 0
    car_h = st.number_input("ارتفاع الكابينة", 2000, 2800, 2200, 50)

    st.divider()
    st.header("🚪 الأبواب والثقل والمواصفات")
    door_type = st.selectbox("نوع الباب", ["Center 2-Panel (مركزي)", "Telescopic 2-Panel (تلسكوبي)", "Semi-Auto (نصف أوتوماتيك)"])
    open_dir = st.selectbox("اتجاه الفتح", ["Center", "Right Opening", "Left Opening"])
    c_d1, c_d2 = st.columns(2)
    door_w = c_d1.number_input("عرض الباب", 650, 2000, 900, 50)
    door_h = c_d2.number_input("ارتفاع الباب", 1900, 2500, 2050, 50)
    entrance_cfg = st.selectbox("المداخل", ["Single (Front)", "Through 180° (متقابلين)", "Adjacent 90° (متجاورين)"])

    cwt_pos = st.selectbox("موقع الثقل", ["Left", "Right", "Rear"])
    load_kg = st.selectbox("الحمولة (KG)", [320, 400, 450, 630, 800, 1000, 1250, 1600], index=3)
    speed = st.selectbox("السرعة", ["0.63 m/s", "1.0 m/s", "1.6 m/s", "2.0 m/s"], index=1)
    drive_sys = st.selectbox("نظام الجر", ["MRL Gearless (2:1)", "MR Geared (1:1)"])
    car_rail = st.selectbox("سكة الكابينة", ["T89/B (16-62-89)", "T90/B (16-75-90)", "T114/B (16-89-114)"], index=1)
    cwt_rail = st.selectbox("سكة الثقل", ["T50/A (5-50-50)", "T75/B (9-62-75)", "T89/B (16-62-89)"], index=1)

    c_v1, c_v2, c_v3 = st.columns(3)
    stops = c_v1.number_input("الوقفات", 2, 40, 4, 1)
    pit_mm = c_v2.number_input("الحفرة", 400, 3000, 1200, 50)
    oh_mm = c_v3.number_input("العلوي", 2600, 6000, 3600, 50)

raw_inputs = {
    "client": client, "project": project, "ref_no": ref_no, "rev": rev, "status_tag": status_tag,
    "shaft_mat": shaft_mat, "shaft_w": shaft_w, "shaft_d": shaft_d,
    "stops": stops, "travel_mm": (stops - 1) * 3200, "pit_mm": pit_mm, "oh_mm": oh_mm, "ffl_mm": 70,
    "door_type": door_type, "open_dir": open_dir, "door_w": door_w, "door_h": door_h,
    "architrave_w": 80, "entrance_cfg": entrance_cfg,
    "car_w": car_w, "car_d": car_d, "car_h": car_h,
    "cwt_pos": cwt_pos, "cwt_filler": "Cast Iron (حديد زهر)", "load_kg": load_kg,
    "speed": speed, "drive_sys": drive_sys, "car_rail": car_rail, "cwt_rail": cwt_rail,
}

p = solve_elevator_design(raw_inputs)
p["stops"] = stops
if p["warnings"]:
    for w in p["warnings"]:
        st.warning(f"⚠️ {w}")

k1, k2, k3, k4 = st.columns(4)
k1.markdown(f"<div class='kpi-card'><div class='kpi-title'>مقاس الكابينة الداخلي</div><div class='kpi-val'>{p['cw']} × {p['cd']} mm</div></div>", unsafe_allow_html=True)
k2.markdown(f"<div class='kpi-card'><div class='kpi-title'>مسافة السكك (Car DBG)</div><div class='kpi-val'>{p['car_dbg']} mm</div></div>", unsafe_allow_html=True)
k3.markdown(f"<div class='kpi-card'><div class='kpi-title'>مقاس فتحة الباب</div><div class='kpi-val'>{p['dop_w']} × {p['dop_h']} mm</div></div>", unsafe_allow_html=True)
k4.markdown(f"<div class='kpi-card'><div class='kpi-title'>الحمولة والسرعة</div><div class='kpi-val'>{p['load_kg']} KG • {p['speed']}</div></div>", unsafe_allow_html=True)

cad_pdf_bytes = render_cad_sheet_pdf(p)
cad_dxf_bytes = render_cad_sheet_dxf(p)
file_base = f"{p['ref_no']}{p['rev']}{p['sw_nom']}x{p['sd_nom']}"

st.write("")
c_b1, c_b2 = st.columns(2)
c_b1.download_button("📐 تحميل لوحة AutoCAD التنفيذية (.DXF — مقياس 1:1)", data=cad_dxf_bytes, file_name=f"{file_base}.dxf", mime="application/dxf", use_container_width=True, type="primary")
c_b2.download_button("📄 تحميل لوحة CAD للطباعة (.PDF — A4 Landscape)", data=cad_pdf_bytes, file_name=f"{file_base}_CAD.pdf", mime="application/pdf", use_container_width=True)

doc = fitz.open(stream=cad_pdf_bytes, filetype="pdf")
pix = doc[0].get_pixmap(dpi=220)
st.image(pix.tobytes("png"), use_container_width=True)
