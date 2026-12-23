import streamlit as st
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
    background: linear-gradient(90deg, #1e3a8a, #0284c7);
    color: white; font-weight: 800; border-radius: 10px; padding: 12px 20px; border: none; width: 100%;
}
</style>
""", unsafe_allow_html=True)

logo_html = f"<img src='data:image/jpeg;base64,{logo_data}' style='height:80px;border-radius:12px;background:#fff;padding:6px;box-shadow:0 4px 12px rgba(0,0,0,0.3);'>" if logo_data else ""
banner_html = f"<img src='data:image/jpeg;base64,{bg_data}' style='width:100%;height:175px;object-fit:cover;border-radius:12px;opacity:0.88;margin-top:14px;border:1.5px solid rgba(186,230,253,0.45);display:block;'>" if bg_data else ""

st.markdown(f"""
<div style="background:linear-gradient(135deg,#0f172a 0%,#1e3a8a 100%);color:#fff;padding:20px 26px;border-radius:16px;margin-bottom:18px;border-bottom:4px solid #0284c7;box-shadow:0 8px 24px rgba(15,23,42,0.22);direction:rtl;">
  <div style="display:flex;justify-content:space-between;align-items:center;width:100%;">
    <div style="display:flex;align-items:center;gap:16px;">
      {logo_html}
      <div>
        <h1 style="margin:0;font-size:24px;font-weight:900;color:#ffffff;">ELEVATION TECH — منصة هندسة وتركيبات المصاعد</h1>
        <p style="margin:6px 0 0 0;font-size:13.5px;font-weight:700;color:#bae6fd;">المواصفات الفنية والمخططات التنفيذية المعتمدة حسب كود البناء السعودي (SBC 1101) وكود (EN 81-20)</p>
      </div>
    </div>
    <div style="text-align:left;font-size:12px;color:#e0f2fe;white-space:nowrap;">
      <b style="color:#fff;">Riyadh • KSA</b><br>Engineering & Field Operations
    </div>
  </div>
  {banner_html}
</div>
""", unsafe_allow_html=True)

t1, t2, t3, t4 = st.tabs([
    "📐 المخطط الهندسي للبئر (Shop Drawing)",
    "🛠️ تقرير الصيانة الدورية",
    "🔍 تقرير المعاينة الفنية",
    "💰 عرض السعر المعتمد"
])

with t1:
    p1, p2 = st.columns(2)
    proj_client = p1.text_input("اسم العميل / المشروع:", "مشروع سكني / تجاري - الرياض", key="p_cli")
    proj_loc = p2.text_input("عنوان المشروع / الموقع:", "الرياض - المملكة العربية السعودية", key="p_loc")

    c1, c2, c3 = st.columns(3)
    sw = c1.number_input("عرض البئر الصافي (سم):", 100, 450, 180)
    sd = c2.number_input("عمق البئر الصافي (سم):", 100, 450, 180)
    shaft_mat = c3.selectbox("نوع هيكل البئر:", ["خرسانة مسلحة (Concrete)", "هيكل حديدي (Steel Structure)"])

    c4, c5, c6 = st.columns(3)
    load_opt = c4.selectbox("الحمولة المطلوبة:", ["تلقائي حسب المقاس", "320 كجم (4 أشخاص)", "450 كجم (6 أشخاص)", "630 كجم (8 أشخاص)", "800 كجم (10 أشخاص)", "1000 كجم (13 شخص)"])
    dtype = c5.selectbox("نوع الأبواب:", ["أوتوماتيك وسطي (Center)", "أوتوماتيك تلسكوبي (Telescopic)", "نصف أوتوماتيك (Semi-Auto)"])
    door_op = c6.selectbox("عرض فتحة الباب (سم):", [70, 75, 80, 85, 90, 100, 110], index=2)

    c7, c8, c9 = st.columns(3)
    cw = c7.selectbox("جهة ثقل الموازنة:", ["يسار (Left)", "يمين (Right)", "خلف الكابينة (Rear)"])
    rail_opt = c8.selectbox("مقاس السكك (كابينة / ثقل):", ["تلقائي حسب الحمولة", "T70 + T50", "T90 + T75", "T127 + T90"])
    doors_cfg = c9.radio("توزيع الأبواب:", ["باب واحد (0°)", "بابان متقابلان (180°)", "بابان متجاوران (90°)"], horizontal=True)

    c10, c11, c12, c13 = st.columns(4)
    m_type = c10.selectbox("نظام التعليق والجر:", ["GMR 2:1 (بدون غرفة)", "MR 1:1 (بغرفة)", "MR 2:1 (بغرفة)"])
    stops = c11.number_input("عدد الوقفات:", 2, 30, 4)
    speed = c12.selectbox("السرعة (م/ث):", ["1.0 m/s", "1.6 m/s", "2.0 m/s"])
    pit_cm = c13.number_input("عمق الحفرة Pit (سم):", 30, 320, 150)
    oh_cm = st.number_input("الارتفاع العلوي OH (سم):", 340, 600, 400)

    if st.button("اعتماد الحساب وتجهيز المخطط والـ PDF الهندسي ✨"):
        ld_cm, clr_cm, cd_door_cm = (16.5, 3.0, 11.5) if "تلسكوبي" in dtype else (12.5, 3.0, 7.5)
        d_zone = ld_cm + clr_cm + cd_door_cm
        is_90, is_180 = "90°" in doors_cfg, "180°" in doors_cfg

        if is_90:
            cw = "يمين (Right)"
            max_w, max_d = sw - (25 + d_zone), sd - (16 + d_zone)
        elif is_180:
            cw = "يسار (Left)" if "خلف" in cw else cw
            max_w, max_d = sw - 45, sd - (11 + d_zone * 2)
        else:
            max_w, max_d = (sw - 45, sd - (11 + d_zone)) if "خلف" not in cw else (sw - 40, sd - (26 + d_zone))

        if max_w < 75 or max_d < 85:
            st.error("⚠️ أبعاد البئر ضيقة ولا تكفي حسب كود EN 81-20.")
        else:
            en_limits = {320: (0.90, 4), 450: (1.30, 6), 630: (1.66, 8), 800: (2.00, 10), 1000: (2.40, 13)}
            if load_opt == "تلقائي حسب المقاس":
                area_raw = (max_w / 100) * (max_d / 100)
                load = next((k for k, (lim, _) in en_limits.items() if area_raw <= lim), 1000)
            else:
                load = int(load_opt.split()[0])

            max_area, prs = en_limits[load]
            cab_w, cab_d = int(max_w), int(max_d)
            if (cab_w / 100) * (cab_d / 100) > max_area:
                ratio = (max_area / ((cab_w / 100) * (cab_d / 100))) ** 0.5
                cab_w, cab_d = int(cab_w * ratio), int(cab_d * ratio)

            if door_op > (cab_d if is_90 else cab_w):
                st.error(f"⚠️ عرض فتحة الباب ({door_op} سم) أكبر من عرض واجهة الكابينة.")
            else:
                if rail_opt == "تلقائي حسب الحمولة":
                    car_rail, cwt_rail = ("T70", "T50") if load <= 450 else (("T90", "T75") if load <= 1000 else ("T127", "T90"))
                else:
                    car_rail, cwt_rail = rail_opt.split(" + ")

                r1_kn = round((load * 2.2 + 950) * 9.81 / 1000, 1)
                r2_kn = round((load * 1.4 + 650) * 9.81 / 1000, 1)

                data_dict = {
                    "client": proj_client, "location": proj_loc, "shaft_mat": shaft_mat,
                    "sw": sw, "sd": sd, "cab_w": cab_w, "cab_d": cab_d,
                    "load": load, "prs": prs, "stops": stops, "speed": speed,
                    "m_type": m_type, "dtype": dtype, "door_op": door_op,
                    "doors_cfg": doors_cfg, "cw": cw,
                    "car_rail": car_rail, "cwt_rail": cwt_rail,
                    "pit_cm": pit_cm, "oh_cm": oh_cm, "r1_kn": r1_kn, "r2_kn": r2_kn
                }

                st.success(f"✅ تم اعتماد التصميم الهندسي: الكابينة {cab_w}×{cab_d} سم | الحمولة {load} كجم ({prs} أشخاص) | ردود الأفعال R1={r1_kn} kN")

                pdf_bytes = build_shop_drawing_pdf(data_dict)
                st.download_button(
                    label="📥 تحميل التقرير الهندسي والمخطط التنفيذي PDF (3 صفحات A4 نظيفة 100%)",
                    data=pdf_bytes,
                    file_name=f"ElevationTech_ShopDrawing_{datetime.now().strftime('%Y%m%d')}.pdf",
                    mime="application/pdf"
                )

with t2:
    st.info("🛠️ نموذج تقرير الصيانة الدورية — جاهز للتشغيل")
with t3:
    st.info("🔍 نموذج تقرير المعاينة الفنية — جاهز للتشغيل")
with t4:
    st.info("💰 نموذج عرض السعر المعتمد — جاهز للتشغيل")
