import io
import base64
import streamlit as st
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from engineering_solver import solve_elevator_design
from cad_exporter import build_dxf_bytes
from pdf_reporter import build_pdf_bytes

st.set_page_config(
    page_title="إيليفيشن تك للمصاعد | المكتب الفني والتصنيع",
    page_icon="🏗️",
    layout="wide",
    initial_sidebar_state="expanded",
)

def _get_bg_css():
    try:
        with open("bg_elevators.jpg", "rb") as f:
            b64 = base64.b64encode(f.read()).decode()
        return f"""
        .stApp {{
            background: linear-gradient(rgba(248, 250, 252, 0.94), rgba(248, 250, 252, 0.96)),
                        url("data:image/jpeg;base64,{b64}") center/cover fixed;
        }}
        """
    except Exception:
        return ".stApp { background-color: #f8fafc; }"

st.markdown(f"""
<style>
@import url('https://googleapis.com');
{_get_bg_css()}
html, body, [class*="css"] {{ font-family: 'Cairo', sans-serif; direction: rtl; text-align: right; }}
.hero-banner {{
    background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);
    color: white; padding: 18px 24px; border-radius: 14px;
    border-bottom: 4px solid #38bdf8; margin-bottom: 18px;
    box-shadow: 0 4px 12px rgba(15, 23, 42, 0.15);
}}
.hero-banner h1 {{ margin: 0; font-size: 1.55rem; font-weight: 800; color: #ffffff; }}
.hero-banner p {{ margin: 4px 0 0 0; font-size: 0.92rem; color: #cbd5e1; }}
div[data-testid="stMetric"] {{
    background: #ffffff; border: 1px solid #cbd5e1;
    padding: 12px 16px; border-radius: 10px;
    box-shadow: 0 2px 5px rgba(0,0,0,0.03);
}}
</style>
""", unsafe_allow_html=True)

def render_live_plan_preview(p: dict):
    fig, ax = plt.subplots(figsize=(7.5, 6.2), dpi=130)
    W, D = float(p["sw_nom"]), float(p["sd_nom"])
    wt = 150.0 if p["is_steel"] else 200.0

    # Shaft Outer & Inner Walls
    ax.add_patch(patches.Rectangle((-wt, -wt), W + 2 * wt, D + 2 * wt, facecolor="#e2e8f0", edgecolor="#0f172a", lw=1.8))
    ax.add_patch(patches.Rectangle((0, 0), W, D, facecolor="#ffffff", edgecolor="#0f172a", lw=1.5))

    # Car & Sling
    cx1, cy1 = float(p["car_x1"]), float(p["car_y1"])
    cw_o, cd_o = float(p["car_outer_w"]), float(p["car_outer_d"])
    clx, cly = float(p["car_cx"]), float(p["car_cy"])
    ax.add_patch(patches.Rectangle((cx1 - 45, cly - 70), cw_o + 90, 140, facecolor="#cbd5e1", edgecolor="#334155", lw=1.0))
    ax.add_patch(patches.Rectangle((cx1, cy1), cw_o, cd_o, facecolor="#f8fafc", edgecolor="#0f172a", lw=1.8))
    ax.add_patch(patches.Rectangle((cx1 + 35, cy1 + 35), p["cw"], p["cd"], facecolor="#ffffff", edgecolor="#475569", lw=1.0))

    # Centerlines
    ax.plot([clx, clx], [-wt - 100, D + wt + 100], color="#dc2626", ls="--", lw=0.8)
    ax.plot([-wt - 100, W + wt + 100], [cly, cly], color="#dc2626", ls="--", lw=0.8)

    # Guide Rails & Brackets
    rlx, rrx = float(p["rl_x"]), float(p["rr_x"])
    ax.add_patch(patches.Rectangle((0, cly - 35), rlx - 45, 70, facecolor="#94a3b8", edgecolor="#0f172a", lw=0.8))
    ax.add_patch(patches.Rectangle((rrx + 45, cly - 35), W - (rrx + 45), 70, facecolor="#94a3b8", edgecolor="#0f172a", lw=0.8))
    ax.plot([rlx, rlx], [cly - 45, cly + 45], color="#059669", lw=3.0)
    ax.plot([rrx, rrx], [cly - 45, cly + 45], color="#059669", lw=3.0)

    # Counterweight
    cwx1, cwx2 = float(p["cwt_x1"]), float(p["cwt_x2"])
    cwy1, cwy2 = float(p["cwt_y1"]), float(p["cwt_y2"])
    ax.add_patch(patches.Rectangle((cwx1, cwy1), cwx2 - cwx1, cwy2 - cwy1, facecolor="#fef08a", edgecolor="#854d0e", lw=1.5))

    # Doors
    dx1, dop = float(p["door_x1"]), float(p["dop_w"])
    ax.add_patch(patches.Rectangle((dx1, -wt), dop, wt, facecolor="#ffffff", edgecolor="none"))
    ax.add_patch(patches.Rectangle((dx1, -85), dop, 75, facecolor="#dc2626", edgecolor="#7f1d1d", lw=1.0))
    ax.add_patch(patches.Rectangle((dx1 - 80, cy1 - 105), dop + 160, 85, facecolor="#0284c7", edgecolor="#0c4a6e", lw=1.0))
    if p["is_180"]:
        ax.add_patch(patches.Rectangle((dx1, D), dop, wt, facecolor="#ffffff", edgecolor="none"))
        ax.add_patch(patches.Rectangle((dx1, D + 10), dop, 75, facecolor="#dc2626", edgecolor="#7f1d1d", lw=1.0))

    # Key Annotations
    ax.text(clx, cly + 40, f"CABIN\n{p['cw']} x {p['cd']} mm", ha="center", va="center", fontsize=8.5, fontweight="bold", color="#0f172a")
    ax.text((cwx1 + cwx2) / 2.0, (cwy1 + cwy2) / 2.0, "CWT", ha="center", va="center", fontsize=7.5, fontweight="bold", color="#713f12")
    ax.text(W / 2.0, -wt - 130, f"SHAFT WIDTH: {p['sw_nom']} mm | DOOR: {p['dop_w']} mm", ha="center", va="top", fontsize=8, fontweight="bold", color="#1e3a8a")
    ax.text(W + wt + 80, D / 2.0, f"SHAFT DEPTH: {p['sd_nom']} mm", ha="left", va="center", rotation=90, fontsize=8, fontweight="bold", color="#1e3a8a")

    ax.set_xlim(-wt - 220, W + wt + 260)
    ax.set_ylim(-wt - 260, D + wt + 200)
    ax.set_aspect("equal")
    ax.axis("off")
    plt.tight_layout()
    return fig
    # Header
col_h1, col_h2 = st.columns([5, 1])
with col_h1:
    st.markdown("""
    <div class="hero-banner">
      <h1>🏗️ شركة إيليفيشن تك للمصاعد — منظومة التصميم التنفيذي والتصنيع (AutoCAD & PDF)</h1>
      <p>إعداد واعتماد المكتب الفني: م. بهاء منصور | الرياض - المملكة العربية السعودية (EN 81-20 / SBC 1101)</p>
    </div>
    """, unsafe_allow_html=True)
with col_h2:
    try:
        st.image("elevation logo.jpeg", use_container_width=True)
    except Exception:
        pass

with st.sidebar:
    st.header("📋 1. بيانات المشروع والاعتماد")
    client = st.text_input("اسم العميل", value="شركة التطوير العقاري")
    project = st.text_input("المشروع / الموقع", value="الرياض - حي الملقا")
    ref_no = st.text_input("رقم المرجع (Ref)", value="ET-2026-01")
    c_r1, c_r2 = st.columns(2)
    rev = c_r1.selectbox("المراجعة", ["REV.0", "REV.1", "REV.2", "IFC"])
    status_tag = c_r2.selectbox("حالة اللوحة", ["FOR APPROVAL", "FOR CONSTRUCTION"])

    st.divider()
    st.header("🧱 2. البئر والارتفاعات")
    shaft_mat = st.selectbox("نوع هيكل البئر", ["Concrete (خرسانة مسلحة)", "Steel Structure (هيكل حديدي)"])
    c_s1, c_s2 = st.columns(2)
    shaft_w = c_s1.number_input("عرض البئر (mm)", 1100, 5000, 1800, 10)
    shaft_d = c_s2.number_input("عمق البئر (mm)", 1100, 5000, 2000, 10)

    c_v1, c_v2 = st.columns(2)
    stops = c_v1.number_input("عدد الوقفات", 2, 40, 4, 1)
    travel_mm = c_v2.number_input("المشوار Travel (mm)", 2500, 120000, 9600, 100)

    c_v3, c_v4 = st.columns(2)
    pit_mm = c_v3.number_input("الحفرة Pit (mm)", 400, 3000, 1200, 50)
    oh_mm = c_v4.number_input("العلوي OH (mm)", 2600, 6000, 3600, 50)
    ffl_mm = st.number_input("تشطيب البلاط FFL (mm)", 0, 200, 70, 5)

    st.divider()
    st.header("🚪 3. الأبواب والكابينة والثقل")
    door_type = st.selectbox("نوع الباب", ["Center 2-Panel (مركزي)", "Telescopic 2-Panel (تلسكوبي)", "Semi-Auto (نصف أوتوماتيك)"])
    open_dir = st.selectbox("اتجاه الفتح", ["Center", "Right Opening", "Left Opening"])
    c_d1, c_d2 = st.columns(2)
    door_w = c_d1.number_input("عرض فتحة الباب (mm)", 650, 2000, 900, 50)
    door_h = c_d2.number_input("ارتفاع فتحة الباب (mm)", 1900, 2500, 2050, 50)
    architrave_w = st.number_input("عرض برواز الباب (mm)", 40, 150, 80, 10)
    entrance_cfg = st.selectbox("توزيع المداخل", ["Single (Front)", "Through 180° (متقابلين)", "Adjacent 90° (متجاورين)"])

    car_mode = st.radio("تحديد مقاس الكابينة", ["تلقائي (أكبر كابينة متاحة)", "إدخال يدوي محدد"], horizontal=True)
    if car_mode == "إدخال يدوي محدد":
        c_c1, c_c2 = st.columns(2)
        car_w = c_c1.number_input("عرض الكابينة (mm)", 700, 3000, 1100, 10)
        car_d = c_c2.number_input("عمق الكابينة (mm)", 800, 3000, 1400, 10)
    else:
        car_w, car_d = 0, 0
    car_h = st.number_input("ارتفاع الكابينة (mm)", 2000, 2800, 2200, 50)

    cwt_pos = st.selectbox("موقع ثقل الموازنة", ["Left", "Right", "Rear"])
    cwt_filler = st.selectbox("حشو الثقل", ["Cast Iron (حديد زهر)", "Concrete Blocks (خرسانة)"])
    load_kg = st.selectbox("الحمولة (KG)", [320, 400, 450, 630, 800, 1000, 1250, 1600], index=3)
    speed = st.selectbox("السرعة", ["0.63 m/s", "1.0 m/s", "1.6 m/s", "2.0 m/s"], index=1)
    drive_sys = st.selectbox("نظام الجر", ["MRL Gearless (2:1)", "MR Geared (1:1)", "Hydraulic (2:1)"])
    car_rail = st.selectbox("سكة الكابينة", ["T89/B (16-62-89)", "T90/B (16-75-90)", "T114/B (16-89-114)"], index=1)
    cwt_rail = st.selectbox("سكة الثقل", ["T50/A (5-50-50)", "T75/B (9-62-75)", "T89/B (16-62-89)"], index=1)

raw_inputs = {
    "client": client, "project": project, "ref_no": ref_no, "rev": rev, "status_tag": status_tag,
    "shaft_mat": shaft_mat, "shaft_w": shaft_w, "shaft_d": shaft_d,
    "stops": stops, "travel_mm": travel_mm, "pit_mm": pit_mm, "oh_mm": oh_mm, "ffl_mm": ffl_mm,
    "door_type": door_type, "open_dir": open_dir, "door_w": door_w, "door_h": door_h,
    "architrave_w": architrave_w, "entrance_cfg": entrance_cfg,
    "car_w": car_w, "car_d": car_d, "car_h": car_h,
    "cwt_pos": cwt_pos, "cwt_filler": cwt_filler, "load_kg": load_kg,
    "speed": speed, "drive_sys": drive_sys, "car_rail": car_rail, "cwt_rail": cwt_rail,
}

p = solve_elevator_design(raw_inputs)

if p["warnings"]:
    for w in p["warnings"]:
        st.warning(f"⚠️ تنبيه هندسي: {w}")
else:
    st.success("✅ جميع المقاسات والخلوصات مطابقة للكود الهندسي وخالية من أي تعارض أو ترحيل (Zero Shift).")

k1, k2, k3, k4 = st.columns(4)
k1.metric("مقاس الكابينة الداخلي", f"{p['cw']} × {p['cd']} mm", f"المساحة {p['car_area_m2']} m²")
k2.metric("مسافة السكك (Car DBG)", f"{p['car_dbg']} mm", f"كونسولة يسار {p['bkt_l']} | يمين {p['bkt_r']}")
k3.metric("الفتحة الإنشائية الخام", f"{p['rough_w']} × {p['rough_h']} mm", f"باب {p['dop_w']} × {p['dop_h']}")
k4.metric("الحمولة والارتفاع الكلي", f"{p['load_kg']} KG ({p['persons']}P)", f"إجمالي البئر {p['total_h']} mm")

file_base = f"{p['ref_no']}{p['rev']}{p['sw_nom']}x{p['sd_nom']}"
dxf_data = build_dxf_bytes(p)
pdf_data = build_pdf_bytes(p)

col_dl1, col_dl2 = st.columns(2)
col_dl1.download_button(
    label="📐 تحميل لوحة AutoCAD التنفيذية (.DXF — مقياس 1:1)",
    data=dxf_data,
    file_name=f"{file_base}.dxf",
    mime="application/dxf",
    use_container_width=True,
    type="primary",
)
col_dl2.download_button(
    label="📄 تحميل حزمة الاعتماد والمصنع (.PDF — 3 صفحات)",
    data=pdf_data,
    file_name=f"{file_base}.pdf",
    mime="application/pdf",
    use_container_width=True,
)

tab1, tab2, tab3 = st.tabs(["📐 المعاينة الحية للمسقط الأفقي", "🏭 جدول تقطيع المصنع والكميات (BOM)", "📋 ملخص الحسابات الإنشائية"])

with tab1:
    st.pyplot(render_live_plan_preview(p), use_container_width=False)

with tab2:
    st.subheader("جدول تقطيع ألواح الكابينة للمصنع (Factory Sheet Metal Cut-List)")
    st.table([item for item in p["cut_list"] if item["qty"] > 0])
    st.subheader("كميات السكك والحبال والكونسولات")
    st.table([
        {"البند": "طول عمود السكة الكلي", "القيمة": f"{p['rail_total_len']} mm ({p['rail_bars_5m']} عود 5 متر لكل خط)"},
        {"البند": "عدد مستويات الكونسولات", "القيمة": f"{p['bkt_levels']} مستوى (تباعد ≤ 2000 mm)"},
        {"البند": "حبال الجر الفولاذية", "القيمة": f"{p['ropes_count']} حبال قطر {p['rope_dia']} (إجمالي {p['total_rope_m']} متر)"},
        {"البند": "الكابل المرن (Travelling)", "القيمة": f"{p['trav_cable_m']} متر"},
    ])

with tab3:
    st.table([
        {"المعامل الهندسي": "المقاس الإنشائي الصافي للبئر", "القيمة": f"{p['sw_net']} × {p['sd_net']} mm (تفاوت {p['plumb_tol']} mm)"},
        {"المعامل الهندسي": "مركز الكابينة (Car CL X / Y)", "القيمة": f"X = {p['car_cx']} mm | Y = {p['car_cy']} mm"},
        {"المعامل الهندسي": "أكتاف باب الدور (Jambs L / R)", "القيمة": f"يسار: {p['jamb_l']} mm | يمين: {p['jamb_r']} mm"},
        {"المعامل الهندسي": "الخلوص الأمامي والخلفي", "القيمة": f"أمامي: {p['fgap']} mm | خلفي: {p['rgap']} mm"},
    ])
    
