import streamlit as st
import streamlit.components.v1 as components
from datetime import datetime

LT, GT = chr(60), chr(62)
def tag(t, body="", **a):
    attrs = "".join(f" {k.replace('_','-')}='{v}'" for k, v in a.items())
    return f"{LT}{t}{attrs}{GT}{body}{LT}/{t}{GT}" if body != "" else f"{LT}{t}{attrs}/{GT}"

st.set_page_config(page_title="Elevation Tech | منصة هندسة المصاعد", page_icon="🛗", layout="wide")

import base64, os

def img_b64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode()
    return ""

logo_data = img_b64("elevation logo.jpeg") or img_b64("logo.png")
bg_data = img_b64("bg_elevators.png") or img_b64("bg_elevators.jpg")

bg_style = (
    f"background: linear-gradient(135deg, rgba(15,23,42,0.82) 0%, rgba(30,58,138,0.75) 100%), url('data:image/png;base64,{bg_data}') center/cover no-repeat;"
    if bg_data else
    "background: linear-gradient(135deg, #0f172a 0%, #1e3a8a 100%);"
)

css = (
    "@import url('https://googleapis.com');"
    "html, body, [class*='css'] { font-family: 'Cairo', sans-serif; direction: rtl; text-align: right; }"
    f".header-box {{ {bg_style} color: white; padding: 20px 26px; border-radius: 16px; margin-bottom: 18px; border-bottom: 4px solid #0284c7; display: flex; justify-content: space-between; align-items: center; gap: 16px; box-shadow: 0 6px 20px rgba(15,23,42,0.18); -webkit-print-color-adjust: exact; print-color-adjust: exact; }}"
    ".header-box h1 { margin: 0; font-size: 23px; font-weight: 900; }"
    ".header-box p { margin: 5px 0 0 0; font-size: 13px; color: #bae6fd; }"
    ".report-footer { margin-top: 18px; padding-top: 10px; border-top: 2px solid #1e3a8a; display: flex; justify-content: space-between; font-size: 11px; color: #475569; }"
    "div.stButton > button { background: linear-gradient(90deg, #1e3a8a, #0284c7); color: white; font-weight: 700; border-radius: 10px; padding: 10px 20px; border: none; width: 100%; }"
    "@media print {"
    "  header, footer, [data-baseweb='tab-list'], .stButton, .stNumberInput, .stSelectbox, .stTextInput, .stTextArea, .stCheckbox, .stRadio, [data-testid='stSubheader'], [data-testid='stToolbar'], [data-testid='stDecoration'], .no-print { display: none !important; }"
    "  .block-container { padding: 10px !important; max-width: 100% !important; }"
    "  * { -webkit-print-color-adjust: exact !important; print-color-adjust: exact !important; }"
    "}"
)
st.markdown(tag("style", css), unsafe_allow_html=True)

logo_img = (
    tag("img", "", src=f"data:image/jpeg;base64,{logo_data}", style="height:82px; width:auto; border-radius:12px; background:#ffffff; padding:6px; box-shadow:0 4px 12px rgba(0,0,0,0.3);")
    if logo_data else ""
)
elev_banner = (
    tag("img", "", src=f"data:image/jpeg;base64,{bg_data}", style="width:100%; height:180px; object-fit:cover; border-radius:12px; opacity:0.88; margin-top:14px; border:1.5px solid rgba(186,230,253,0.45); display:block;")
    if bg_data else ""
)
hdr_brand = tag("div",
    logo_img + tag("div",
        tag("h1", "ELEVATION TECH — منصة هندسة وتركيبات المصاعد", style="margin:0; font-size:25px; font-weight:900; color:#ffffff; text-shadow:0 2px 6px rgba(0,0,0,0.4);")
        + tag("p", "المواصفات الفنية والمخططات التنفيذية المعتمدة حسب كود البناء السعودي (SBC 1101) وكود (EN 81-20)", style="margin:6px 0 0 0; font-size:13.5px; font-weight:700; color:#bae6fd;")
    ),
    style="display:flex; align-items:center; gap:16px;"
)
hdr_right = tag("div", tag("b", "Riyadh • KSA", style="color:#ffffff;") + tag("br") + "Engineering & Field Operations", style="text-align:left; font-size:12px; color:#e0f2fe; white-space:nowrap;")
hdr_top = tag("div", hdr_brand + hdr_right, style="display:flex; justify-content:space-between; align-items:center; width:100%;")
hdr_full = tag("div", hdr_top + elev_banner, style="background:linear-gradient(135deg,#0f172a 0%,#1e3a8a 100%); color:#ffffff; padding:20px 26px; border-radius:16px; margin-bottom:18px; border-bottom:4px solid #0284c7; box-shadow:0 8px 24px rgba(15,23,42,0.22); direction:rtl;")
st.markdown(hdr_full, unsafe_allow_html=True)
def signature_pad(pad_id="sig1", label="توقيع المهندس / الفني المعتمد (يعمل باللمس والماوس)"):
    js = (
        f"(function(){{const c=document.getElementById('{pad_id}'),x=c.getContext('2d');"
        "x.strokeStyle='#0f172a';x.lineWidth=2.2;x.lineCap='round';let d=false;"
        "function p(e){const r=c.getBoundingClientRect(),sx=c.width/r.width,sy=c.height/r.height;"
        "const cx=e.touches?e.touches[0].clientX:e.clientX,cy=e.touches?e.touches[0].clientY:e.clientY;"
        "return{x:(cx-r.left)*sx,y:(cy-r.top)*sy};}"
        "function s(e){e.preventDefault();d=true;const pt=p(e);x.beginPath();x.moveTo(pt.x,pt.y);}"
        "function m(e){if(!d)return;e.preventDefault();const pt=p(e);x.lineTo(pt.x,pt.y);x.stroke();}"
        "function u(e){if(d){e.preventDefault();d=false;}}"
        "c.addEventListener('mousedown',s);c.addEventListener('mousemove',m);window.addEventListener('mouseup',u);"
        "c.addEventListener('touchstart',s,{passive:false});c.addEventListener('touchmove',m,{passive:false});c.addEventListener('touchend',u,{passive:false});"
        f"window.clr_{pad_id}=function(){{x.clearRect(0,0,c.width,c.height);}};}})();"
    )
    box = tag("div",
        tag("div", f"✍️ {label}", style="font-weight:bold;font-size:13px;color:#1e3a8a;margin-bottom:4px;")
        + tag("canvas", " ", id=pad_id, width="520", height="130", style="border:1.5px dashed #0284c7;border-radius:10px;background:#f8fafc;touch-action:none;width:100%;max-width:520px;cursor:crosshair;")
        + tag("div", tag("button", "🗑️ مسح التوقيع", type="button", onclick=f"clr_{pad_id}()", class_="no-print", style="background:#ef4444;color:white;border:none;padding:4px 14px;border-radius:6px;font-size:12px;cursor:pointer;"), style="margin-top:5px;"),
        style="direction:rtl;font-family:Cairo,sans-serif;margin:8px 0;"
    ) + tag("script", js)
    components.html(box, height=195)

def render_report_card(title, meta_dict, body_html, pad_id):
    wm_html = (
        tag("img", "", src=f"data:image/png;base64,{logo_data}", style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%);width:260px;opacity:0.08;pointer-events:none;z-index:0;")
        if logo_data else
        tag("div", "ELEVATION TECH", style="position:absolute;top:50%;left:50%;transform:translate(-50%,-50%) rotate(-20deg);font-size:44px;font-weight:900;color:#1e3a8a;opacity:0.07;pointer-events:none;z-index:0;white-space:nowrap;")
    )
    rows_html = "".join(
        tag("div", tag("span", k, style="color:#64748b;font-size:11px;") + tag("br") + tag("b", str(v), style="color:#0f172a;font-size:13px;"), style="background:#f8fafc;padding:8px 12px;border-radius:8px;border-right:3px solid #0284c7;")
        for k, v in meta_dict.items()
    )
    top_bar = tag("div",
        tag("div", tag("div", title, style="font-size:18px;font-weight:900;color:#1e3a8a;") + tag("div", "Elevation Tech • الرياض - المملكة العربية السعودية • SBC 1101", style="font-size:11px;color:#64748b;"))
        + tag("div", f"📅 {datetime.now().strftime('%Y-%m-%d')}", style="background:#eff6ff;color:#1e3a8a;padding:6px 12px;border-radius:8px;font-weight:bold;font-size:12px;"),
        style="display:flex;justify-content:space-between;align-items:center;border-bottom:2px solid #e2e8f0;padding-bottom:10px;margin-bottom:14px;position:relative;z-index:1;"
    )
    grid = tag("div", rows_html, style="display:grid;grid-template-columns:repeat(auto-fit,minmax(160px,1fr));gap:8px;margin-bottom:14px;position:relative;z-index:1;")
    body_wrap = tag("div", body_html, style="position:relative;z-index:1;")
    footer_bar = tag("div",
        tag("span", "Elevation Tech Elevators • الرياض، المملكة العربية السعودية")
        + tag("span", "معتمد وفق كود البناء السعودي SBC 1101 وكود EN 81-20"),
        class_="report-footer", style="position:relative;z-index:1;"
    )
    card = tag("div", wm_html + top_bar + grid + body_wrap + footer_bar, style="position:relative;overflow:hidden;background:#ffffff;border:1.5px solid #1e3a8a;border-radius:14px;padding:18px;margin-top:12px;direction:rtl;")
    st.markdown(card, unsafe_allow_html=True)
    signature_pad(pad_id=pad_id)
    pbtn = tag("div", tag("button", "🖨️ طباعة / حفظ التقرير PDF", onclick="window.parent.print()", style="background:#059669;color:white;border:none;padding:8px 18px;border-radius:8px;font-family:Cairo,sans-serif;font-weight:bold;cursor:pointer;"), style="direction:rtl;text-align:left;")
    components.html(pbtn, height=48)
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
    door_op = c6.selectbox("عرض فتحة الباب (سم):", [70, 75, 80, 85, 90, 100, 110, 120], index=2)
    c7, c8, c9 = st.columns(3)
    cw = c7.selectbox("جهة ثقل الموازنة:", ["يسار (Left)", "يمين (Right)", "خلف الكابينة (Rear)"])
    door_off_mm = c8.number_input("إزاحة الباب الأمامي عن المركز (مم):", -400, 400, 0, 10)
    rail_opt = c9.selectbox("مقاس السكك (كابينة / ثقل):", ["تلقائي حسب الحمولة", "T70 (10-65-70) + T50 (9-50-50)", "T90 (16-75-90) + T75 (9-65-75)", "T127 (16-89-127) + T90 (16-75-90)"])
    c10, c11 = st.columns(2)
    doors_cfg = c10.radio("توزيع الأبواب:", ["باب واحد (0°)", "بابان متقابلان (180°)", "بابان متجاوران (90°)"], horizontal=True)
    m_type = c11.selectbox("نظام التعليق والجر:", ["GMR 2:1 (ماكينة بدون غرفة ماكينة)", "MR 1:1 (ماكينة علوية بغرفة)", "MR 2:1 (ماكينة علوية بغرفة)"])
    c12, c13, c14, c15 = st.columns(4)
    stops = c12.number_input("عدد الوقفات:", 2, 30, 4)
    speed = c13.selectbox("السرعة (م/ث):", ["1.0 m/s", "1.6 m/s", "2.0 m/s"])
    pit_cm = c14.number_input("عمق الحفرة Pit (سم):", 30, 320, 150)
    oh_cm = c15.number_input("الارتفاع العلوي OH (سم):", 340, 600, 400)

    if st.button("اعتماد الحساب والمخطط التنفيذي ✨", key="btn_cad"):
        ld_cm, clr_cm, cd_door_cm = (16.5, 3.0, 11.5) if "تلسكوبي" in dtype else (12.5, 3.0, 7.5)
        d_zone_cm = ld_cm + clr_cm + cd_door_cm
        is_90 = "90°" in doors_cfg
        is_180 = "180°" in doors_cfg
        if is_90:
            cw = "يمين (Right)"
            max_w, max_d = sw - (25 + d_zone_cm), sd - (16 + d_zone_cm)
        elif is_180:
            cw = "يسار (Left)" if "خلف" in cw else cw
            max_w, max_d = sw - 45, sd - (11 + d_zone_cm * 2)
        else:
            max_w, max_d = (sw - 45, sd - (11 + d_zone_cm)) if "خلف" not in cw else (sw - 40, sd - (26 + d_zone_cm))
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
            cab_w, cab_d = max_w, max_d
            if (cab_w / 100) * (cab_d / 100) > max_area:
                ratio = (max_area / ((cab_w / 100) * (cab_d / 100))) ** 0.5
                cab_w, cab_d = int(cab_w * ratio), int(cab_d * ratio)
            if door_op > (cab_d if is_90 else cab_w):
                st.error(f"⚠️ عرض فتحة الباب ({door_op} سم) أكبر من عرض واجهة الكابينة.")
            else:
                if "وسطي" in dtype and sw < (door_op * 2 + 20):
                    st.warning(f"⚠️ تنبيه هندسي: باب سنتر فتح ({door_op} سم) يحتاج بئراً بعرض لا يقل عن ({door_op*2+20} سم).")
                elif "تلسكوبي" in dtype and sw < (door_op * 1.5 + 20):
                    st.warning(f"⚠️ تنبيه هندسي: باب تلسكوبي ({door_op} سم) يفضل بئراً بعرض ({int(door_op*1.5+20)} سم).")
                def el(t, **a):
                    return tag(t, "", **a)
                def tx(x, y, s, **a):
                    return tag("text", str(s), x=x, y=y, **a)
                def dim_h(x1, x2, y, lbl, col="#0f172a", ty=None):
                    ty = y - 2.5 if ty is None else ty
                    return el("line", x1=x1, y1=y, x2=x2, y2=y, stroke=col, stroke_width="0.65") + el("line", x1=x1, y1=y-3, x2=x1, y2=y+3, stroke=col, stroke_width="0.65") + el("line", x1=x2, y1=y-3, x2=x2, y2=y+3, stroke=col, stroke_width="0.65") + tx((x1+x2)/2, ty, lbl, font_size="6.8", font_weight="bold", fill=col, text_anchor="middle")
                def dim_v(y1, y2, x, lbl, col="#0f172a", tx_off=-3):
                    return el("line", x1=x, y1=y1, x2=x, y2=y2, stroke=col, stroke_width="0.65") + el("line", x1=x-3, y1=y1, x2=x+3, y2=y1, stroke=col, stroke_width="0.65") + el("line", x1=x-3, y1=y2, x2=x+3, y2=y2, stroke=col, stroke_width="0.65") + tx(x+tx_off, (y1+y2)/2, lbl, font_size="6.8", font_weight="bold", fill=col, transform=f"rotate(-90,{x+tx_off},{(y1+y2)/2})", text_anchor="middle")
                if rail_opt == "تلقائي حسب الحمولة":
                    car_rail, cwt_rail = ("10-65-70 (T70)", "9-50-50 (T50)") if load <= 450 else (("16-75-90 (T90)", "9-65-75 (T75)") if load <= 1000 else ("16-89-127 (T127)", "16-75-90 (T90)"))
                else:
                    parts_r = rail_opt.split(" + ")
                    car_rail = f"{parts_r[0].split()[1].strip('()')} ({parts_r[0].split()[0]})"
                    cwt_rail = f"{parts_r[1].split()[1].strip('()')} ({parts_r[1].split()[0]})"

                pully_dia = "320 mm" if "2:1" in m_type else "Direct 1:1"
                car_dbg = int((cab_w + 15) * 10)
                cwt_dbg = int(cab_d * 0.72 * 10)
                sc = min(210 / sw, 210 / sd)
                W, D, cw_px, cd_px, dop_px = sw * sc, sd * sc, cab_w * sc, cab_d * sc, door_op * sc
                ox, oy, wt_c = 84, 58, 16
                is_rear = "خلف" in cw
                is_right = "يمين" in cw
                is_steel = "Steel" in shaft_mat
                cx = (ox + (d_zone_cm + 3.5) * sc) if is_90 else (ox + (W - cw_px) / 2 + (-8 if is_right else (8 if not is_rear else 0)))
                cy = oy + D - (d_zone_cm + 3.5) * sc - cd_px if not is_180 else oy + (D - cd_px) / 2
                ry = cy + cd_px / 2
                jamb_l = max(10, int((sw - door_op) / 2 + door_off_mm / 10))
                jamb_r = max(10, int(sw - door_op - jamb_l))
                sx_front = ox + jamb_l * sc

                pat_c = el("rect", width=18, height=18, fill="#f8fafc") + el("circle", cx=4, cy=5, r=0.8, fill="#2563eb") + el("polygon", points="11,3 14,7 9,7", fill="none", stroke="#2563eb", stroke_width="0.6") + el("circle", cx=14, cy=14, r=0.8, fill="#2563eb") + el("polygon", points="4,12 7,15 3,16", fill="none", stroke="#2563eb", stroke_width="0.6")
                defs_cad = tag("defs", tag("pattern", pat_c, id="concHatch", width="18", height="18", patternUnits="userSpaceOnUse"))
                wall_fill = "#e2e8f0" if is_steel else "url(#concHatch)"
                walls_svg = el("rect", x=ox-wt_c, y=oy-wt_c, width=W+wt_c*2, height=D+wt_c*2, fill=wall_fill, stroke="#0f172a", stroke_width="1.3") + el("rect", x=ox, y=oy, width=W, height=D, fill="#ffffff", stroke="#0f172a", stroke_width="1.1")
                cl_svg = el("line", x1=ox-14, y1=ry, x2=ox+W+14, y2=ry, stroke="#0284c7", stroke_width="0.8", stroke_dasharray="8,3,2,3") + el("line", x1=ox+W/2, y1=oy-14, x2=ox+W/2, y2=oy+D+14, stroke="#0284c7", stroke_width="0.8", stroke_dasharray="8,3,2,3") + tx(ox+W+18, ry+2.5, "CL", font_size="6.5", font_weight="bold", fill="#0284c7") + tx(ox+W/2, oy-17, "CL", font_size="6.5", font_weight="bold", fill="#0284c7", text_anchor="middle")
                
                rl_x, rr_x = cx - 8, cx + cw_px + 8
                if is_90:
                    r1_x, r1_y = cx - 7, cy + 12
                    r2_x, r2_y = cx + cw_px + 7, cy + cd_px - 12
                    rails_svg = beams_svg + el("path", d=f"M{r1_x-7},{r1_y-5} h3 v10 h-3 z M{r1_x-4},{r1_y-1.5} h6 v3 h-6 z", fill="#0f172a") + el("path", d=f"M{r2_x+7},{r2_y-5} h-3 v10 h3 z M{r2_x+4},{r2_y-1.5} h-6 v3 h6 z", fill="#0f172a") + tx((r1_x+r2_x)/2, ry-4, "DIAGONAL RAILS (90°)", font_size="5.5", font_weight="bold", fill="#1e3a8a", text_anchor="middle")
                else:
                    b_l = el("path", d=f"M{ox},{ry-11} h{rl_x-ox-10} v22 h-{rl_x-ox-10} v-3 h{rl_x-ox-13} v-16 h-{rl_x-ox-13} z", fill="#cbd5e1", stroke="#0f172a", stroke_width="0.7")
                    b_r = el("path", d=f"M{ox+W},{ry-11} h-{ox+W-rr_x-10} v22 h{ox+W-rr_x-10} v-3 h-{ox+W-rr_x-13} v-16 h{ox+W-rr_x-13} z", fill="#cbd5e1", stroke="#0f172a", stroke_width="0.7")
                    rail_l = b_l + el("path", d=f"M{rl_x-10},{ry-6} h3 v12 h-3 z M{rl_x-7},{ry-1.5} h8 v3 h-8 z", fill="#0f172a") + el("rect", x=rl_x-1.5, y=ry-5, width=7, height=10, fill="none", stroke="#0f172a", stroke_width="1")
                    rail_r = b_r + el("path", d=f"M{rr_x+10},{ry-6} h-3 v12 h3 z M{rr_x+7},{ry-1.5} h-8 v3 h8 z", fill="#0f172a") + el("rect", x=rr_x-5.5, y=ry-5, width=7, height=10, fill="none", stroke="#0f172a", stroke_width="1")
                    
                    rails_svg = rail_l + rail_r

                if not is_rear:
                    cwt_w_px = 11
                    cwt_x = (ox + W - 18 - cwt_w_px) if is_right else (ox + 18)
                    cwt_h = cd_px * 0.72
                    cwt_y1, cwt_y2 = ry - cwt_h / 2, ry + cwt_h / 2
                    cwt_frame = el("rect", x=cwt_x, y=cwt_y1+3, width=cwt_w_px, height=cwt_h-6, fill="#f8fafc", stroke="#0f172a", stroke_width="1")
                    shoe_t = el("path", d=f"M{cwt_x-0.5},{cwt_y1-3} h12 v3 h-4.5 v5 h-3 v-5 h-4.5 z", fill="#0f172a")
                    shoe_b = el("path", d=f"M{cwt_x-0.5},{cwt_y2+3} h12 v-3 h-4.5 v-5 h-3 v5 h-4.5 z", fill="#0f172a")
                    wx_b = (ox + W) if is_right else ox
                    dir_b = -1 if is_right else 1
                    brk_t = el("path", d=f"M{wx_b},{cwt_y1-11} h{dir_b*(abs(cwt_x+5.5-wx_b)+5)} v8 h{-dir_b*3} v-5 h{-dir_b*(abs(cwt_x+5.5-wx_b)+2)} z", fill="#cbd5e1", stroke="#0f172a", stroke_width="0.75")
                    brk_b = el("path", d=f"M{wx_b},{cwt_y2+11} h{dir_b*(abs(cwt_x+5.5-wx_b)+5)} v-8 h{-dir_b*3} v5 h{-dir_b*(abs(cwt_x+5.5-wx_b)+2)} z", fill="#cbd5e1", stroke="#0f172a", stroke_width="0.75")
                    sh_cwt = "".join(el("line", x1=cwt_x+3+g*1.8, y1=ry-16, x2=cwt_x+3+g*1.8, y2=ry+2, stroke="#0f172a", stroke_width="1.1") for g in range(5))
                    sh_car_x = (cx + cw_px - 26) if is_right else (cx + 10)
                    sh_car = "".join(el("line", x1=sh_car_x, y1=ry-5+g*2, x2=sh_car_x+16, y2=ry-5+g*2, stroke="#0f172a", stroke_width="1.1") for g in range(5))
                    ropes = "".join(el("line", x1=cwt_x+6, y1=ry-14+g*2.5, x2=sh_car_x+8, y2=ry-4+g*2, stroke="#0f172a", stroke_width="0.55") for g in range(4)) if "2:1" in m_type else ""
                    cwt_svg = cwt_frame + shoe_t + shoe_b + brk_t + brk_b + sh_cwt + sh_car + ropes
                    v_chain_l = (el("line", x1=ox, y1=oy, x2=ox-wt_c-10, y2=oy, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox, y1=cwt_y1-11, x2=ox-wt_c-10, y2=cwt_y1-11, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox, y1=cwt_y1, x2=ox-wt_c-10, y2=cwt_y1, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox, y1=cwt_y2, x2=ox-wt_c-10, y2=cwt_y2, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox, y1=cwt_y2+11, x2=ox-wt_c-10, y2=cwt_y2+11, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox, y1=oy+D, x2=ox-wt_c-10, y2=oy+D, stroke="#0f172a", stroke_width="0.5") + dim_v(oy, cwt_y1-11, ox-wt_c-7, f"{int((cwt_y1-11-oy)/sc*10)}") + dim_v(cwt_y1-11, cwt_y1, ox-wt_c-7, "65") + dim_v(cwt_y1, cwt_y2, ox-wt_c-7, f"CW DBG {cwt_dbg}") + dim_v(cwt_y2, cwt_y2+11, ox-wt_c-7, "65") + dim_v(cwt_y2+11, oy+D, ox-wt_c-7, f"{int((oy+D-cwt_y2-11)/sc*10)}")) if not is_90 else ""
                else:
                    cwt_w = cw_px * 0.65
                    cwt_x1, cwt_x2, cwt_y = ox + (W - cwt_w) / 2, ox + (W + cwt_w) / 2, oy + 18
                    cwt_brk_l = el("path", d=f"M{cwt_x1-11},{oy} v16 h11 v-3 h-8 v-13 z", fill="#cbd5e1", stroke="#0f172a", stroke_width="0.85")
                    cwt_brk_r = el("path", d=f"M{cwt_x2+11},{oy} v16 h-11 v-3 h8 v-13 z", fill="#cbd5e1", stroke="#0f172a", stroke_width="0.85")
                    cwt_shoe_l = el("path", d=f"M{cwt_x1-3},{cwt_y-6} v12 h3.5 v-4.5 h5 v-3 h-5 v-4.5 z", fill="#0f172a")
                    cwt_shoe_r = el("path", d=f"M{cwt_x2+3},{cwt_y-6} v12 h-3.5 v-4.5 h-5 v-3 h5 v-4.5 z", fill="#0f172a")
                    cwt_frame_r = el("rect", x=cwt_x1+4, y=cwt_y-4.5, width=cwt_w-8, height=9, fill="#f8fafc", stroke="#0f172a", stroke_width="1")
                    sh_cwt_r = "".join(el("line", x1=(cwt_x1+cwt_x2)/2-8, y1=cwt_y-3+g*1.8, x2=(cwt_x1+cwt_x2)/2+8, y2=cwt_y-3+g*1.8, stroke="#0f172a", stroke_width="1.1") for g in range(5))
                    sh_car_r = "".join(el("line", x1=(cx+cw_px/2)-8, y1=ry-5+g*2, x2=(cx+cw_px/2)+8, y2=ry-5+g*2, stroke="#0f172a", stroke_width="1.1") for g in range(5))
                    ropes_r = "".join(el("line", x1=(cwt_x1+cwt_x2)/2-5+g*3, y1=cwt_y+2, x2=(cx+cw_px/2)-5+g*3, y2=ry-2, stroke="#0f172a", stroke_width="0.55") for g in range(4)) if "2:1" in m_type else ""
                    cwt_svg = cwt_brk_l + cwt_brk_r + cwt_shoe_l + cwt_shoe_r + cwt_frame_r + sh_cwt_r + sh_car_r + ropes_r + dim_h(ox, cwt_x1, oy+10, f"{int((cwt_x1-ox)/sc*10)}", "#0284c7", oy+8) + dim_h(cwt_x1, cwt_x2, oy+10, f"CW DBG {int(cwt_w/sc*10)}", "#0284c7", oy+8) + dim_h(cwt_x2, ox+W, oy+10, f"{int((ox+W-cwt_x2)/sc*10)}", "#0284c7", oy+8)
                    v_chain_l = el("line", x1=ox, y1=oy, x2=ox-wt_c-10, y2=oy, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox, y1=cwt_y, x2=ox-wt_c-10, y2=cwt_y, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox, y1=cy, x2=ox-wt_c-10, y2=cy, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox, y1=oy+D, x2=ox-wt_c-10, y2=oy+D, stroke="#0f172a", stroke_width="0.5") + dim_v(oy, cwt_y, ox-wt_c-7, f"{int((cwt_y-oy)/sc*10)}") + dim_v(cwt_y, cy, ox-wt_c-7, f"{int((cy-cwt_y)/sc*10)}") + dim_v(cy, oy+D, ox-wt_c-7, f"{int((oy+D-cy)/sc*10)}")
                top_chain = (el("line", x1=ox, y1=oy, x2=ox, y2=oy-wt_c-10, stroke="#0f172a", stroke_width="0.5") + el("line", x1=rl_x, y1=ry, x2=rl_x, y2=oy-wt_c-10, stroke="#0f172a", stroke_width="0.5") + el("line", x1=rr_x, y1=ry, x2=rr_x, y2=oy-wt_c-10, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox+W, y1=oy, x2=ox+W, y2=oy-wt_c-10, stroke="#0f172a", stroke_width="0.5") + dim_h(ox, rl_x, oy-wt_c-7, f"{int((rl_x-ox)/sc*10)}") + dim_h(rl_x, rr_x, oy-wt_c-7, f"CAR DBG {car_dbg}") + dim_h(rr_x, ox+W, oy-wt_c-7, f"{int((ox+W-rr_x)/sc*10)}")) if not is_90 else dim_h(ox, ox+W, oy-wt_c-7, f"SHAFT WIDTH {int(sw*10)}", "#0284c7")

                ld_px, clr_px, cd_d_px = ld_cm * sc, clr_cm * sc, cd_door_cm * sc
                d_front = el("rect", x=sx_front, y=oy+D-1, width=dop_px, height=wt_c+2, fill="#ffffff") + el("line", x1=sx_front, y1=oy+D-1, x2=sx_front, y2=oy+D+wt_c+1, stroke="#0f172a", stroke_width="1.2") + el("line", x1=sx_front+dop_px, y1=oy+D-1, x2=sx_front+dop_px, y2=oy+D+wt_c+1, stroke="#0f172a", stroke_width="1.2") + el("rect", x=sx_front-6, y=oy+D-ld_px, width=dop_px+12, height=ld_px, fill="#cbd5e1", stroke="#0f172a", stroke_width="0.9") + el("rect", x=sx_front-6, y=oy+D-ld_px-clr_px-cd_d_px, width=dop_px+12, height=cd_d_px, fill="#ffffff", stroke="#0f172a", stroke_width="0.9") + el("line", x1=sx_front+dop_px/2, y1=oy+D-ld_px-clr_px-cd_d_px, x2=sx_front+dop_px/2, y2=oy+D, stroke="#0f172a", stroke_width="0.8") + tx(sx_front+dop_px/2, oy+D+wt_c+16, "▲ ENTRY 1", font_size="5.5", font_weight="bold", fill="#059669", text_anchor="middle")
                d_extra = ""
                if is_180:
                    d_extra = el("rect", x=sx_front, y=oy-wt_c-1, width=dop_px, height=wt_c+2, fill="#ffffff") + el("line", x1=sx_front, y1=oy-wt_c-1, x2=sx_front, y2=oy+1, stroke="#0f172a", stroke_width="1.2") + el("line", x1=sx_front+dop_px, y1=oy-wt_c-1, x2=sx_front+dop_px, y2=oy+1, stroke="#0f172a", stroke_width="1.2") + el("rect", x=sx_front-6, y=oy, width=dop_px+12, height=ld_px, fill="#cbd5e1", stroke="#0f172a", stroke_width="0.9") + el("rect", x=sx_front-6, y=oy+ld_px+clr_px, width=dop_px+12, height=cd_d_px, fill="#ffffff", stroke="#0f172a", stroke_width="0.9") + tx(sx_front+dop_px/2, oy-wt_c-12, "▼ ENTRY 2 (180°)", font_size="5.5", font_weight="bold", fill="#059669", text_anchor="middle")
                elif is_90:
                    sy_side = cy + (cd_px - dop_px) / 2
                    d_extra = el("rect", x=ox-wt_c-1, y=sy_side, width=wt_c+2, height=dop_px, fill="#ffffff") + el("line", x1=ox-wt_c-1, y1=sy_side, x2=ox+1, y2=sy_side, stroke="#0f172a", stroke_width="1.2") + el("line", x1=ox-wt_c-1, y1=sy_side+dop_px, x2=ox+1, y2=sy_side+dop_px, stroke="#0f172a", stroke_width="1.2") + el("rect", x=ox, y=sy_side-6, width=ld_px, height=dop_px+12, fill="#cbd5e1", stroke="#0f172a", stroke_width="0.9") + el("rect", x=ox+ld_px+clr_px, y=sy_side-6, width=cd_d_px, height=dop_px+12, fill="#ffffff", stroke="#0f172a", stroke_width="0.9") + el("line", x1=ox, y1=sy_side+dop_px/2, x2=ox+ld_px+clr_px+cd_d_px, y2=sy_side+dop_px/2, stroke="#0f172a", stroke_width="0.8") + dim_v(oy, sy_side, ox-wt_c-7, f"{int((sy_side-oy)/sc*10)}") + dim_v(sy_side, sy_side+dop_px, ox-wt_c-7, f"OPEN {int(door_op*10)}", "#059669") + dim_v(sy_side+dop_px, oy+D, ox-wt_c-7, f"{int((oy+D-sy_side-dop_px)/sc*10)}") + tx(ox-wt_c-16, sy_side+dop_px/2, "► ENTRY 2 (90°)", font_size="5.5", font_weight="bold", fill="#059669", transform=f"rotate(-90,{ox-wt_c-16},{sy_side+dop_px/2})", text_anchor="middle")

                cab_dims = el("line", x1=cx+2, y1=cy+cd_px*0.24, x2=cx+cw_px-2, y2=cy+cd_px*0.24, stroke="#dc2626", stroke_width="0.75") + tx(cx+cw_px*0.35, cy+cd_px*0.24-2, f"CW {int(cab_w*10)}", font_size="7", font_weight="bold", fill="#dc2626", text_anchor="middle") + el("line", x1=cx+cw_px*0.84, y1=cy+2, x2=cx+cw_px*0.84, y2=cy+cd_px-2, stroke="#dc2626", stroke_width="0.75") + tx(cx+cw_px*0.84-2.5, cy+cd_px*0.65, f"CD {int(cab_d*10)}", font_size="7", font_weight="bold", fill="#dc2626", transform=f"rotate(-90,{cx+cw_px*0.84-2.5},{cy+cd_px*0.65})", text_anchor="middle") + dim_v(oy, cy, cx+cw_px*0.48, f"{int((cy-oy)/sc*10)}", "#059669", 5) + dim_h(cx+cw_px, ox+W, cy+cd_px*0.45, f"{int((ox+W-(cx+cw_px))/sc*10)}", "#059669", cy+cd_px*0.45-2) + dim_v(oy+D-ld_px, oy+D, sx_front+14, f"{int(ld_cm*10)}", "#dc2626", 5) + dim_v(oy+D-ld_px-clr_px-cd_d_px, oy+D-ld_px-clr_px, sx_front+dop_px-14, f"{int(cd_door_cm*10)}", "#0284c7", 5)
                bot_chain = el("line", x1=ox, y1=oy+D, x2=ox, y2=oy+D+wt_c+20, stroke="#0f172a", stroke_width="0.5") + el("line", x1=sx_front, y1=oy+D, x2=sx_front, y2=oy+D+wt_c+11, stroke="#0f172a", stroke_width="0.5") + el("line", x1=sx_front+dop_px, y1=oy+D, x2=sx_front+dop_px, y2=oy+D+wt_c+11, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox+W, y1=oy+D, x2=ox+W, y2=oy+D+wt_c+20, stroke="#0f172a", stroke_width="0.5") + dim_h(ox, sx_front, oy+D+wt_c+8, f"{jamb_l*10}") + dim_h(sx_front, sx_front+dop_px, oy+D+wt_c+8, f"OPENING {int(door_op*10)}", "#059669") + dim_h(sx_front+dop_px, ox+W, oy+D+wt_c+8, f"{jamb_r*10}") + dim_h(ox, ox+W, oy+D+wt_c+22, f"SHAFT WIDTH {int(sw*10)}", "#0284c7", oy+D+wt_c+30)
                right_chain = el("line", x1=ox+W, y1=oy, x2=ox+W+wt_c+16, y2=oy, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox+W, y1=ry, x2=ox+W+wt_c+9, y2=ry, stroke="#0f172a", stroke_width="0.5") + el("line", x1=ox+W, y1=oy+D, x2=ox+W+wt_c+16, y2=oy+D, stroke="#0f172a", stroke_width="0.5") + dim_v(oy, ry, ox+W+wt_c+6, f"{int((ry-oy)/sc*10)}") + dim_v(ry, oy+D, ox+W+wt_c+6, f"{int((oy+D-ry)/sc*10)}") + dim_v(oy, oy+D, ox+W+wt_c+14, f"SHAFT DEPTH {int(sd*10)}", "#0284c7", 8)
                dim_svg = top_chain + v_chain_l + bot_chain + right_chain + cab_dims
                grid_svg = "".join(el("line", x1=15+i*58, y1=10, x2=15+i*58, y2=22, stroke="#1e3a8a", stroke_width="0.8") + tx(44+i*58, 19, "ABCDEFG"[i], font_size="8", font_weight="bold", fill="#1e3a8a", text_anchor="middle") + el("line", x1=15+i*58, y1=408, x2=15+i*58, y2=420, stroke="#1e3a8a", stroke_width="0.8") + tx(44+i*58, 417, "ABCDEFG"[i], font_size="8", font_weight="bold", fill="#1e3a8a", text_anchor="middle") for i in range(7)) + "".join(el("line", x1=12, y1=22+i*77.2, x2=26, y2=22+i*77.2, stroke="#1e3a8a", stroke_width="0.8") + tx(19, 64+i*77.2, str(5-i), font_size="8", font_weight="bold", fill="#1e3a8a", text_anchor="middle") + el("line", x1=614, y1=22+i*77.2, x2=628, y2=22+i*77.2, stroke="#1e3a8a", stroke_width="0.8") + tx(621, 64+i*77.2, str(5-i), font_size="8", font_weight="bold", fill="#1e3a8a", text_anchor="middle") for i in range(5))
                rail_sec = el("path", d="M582,175 h16 v3 h-6 v14 h-4 v-14 h-6 z", fill="none", stroke="#1e3a8a", stroke_width="1") + tx(590, 173, "X", font_size="5.5", fill="#dc2626", text_anchor="middle") + tx(578, 185, "Y", font_size="5.5", fill="#dc2626") + tx(590, 198, "Z", font_size="5.5", fill="#dc2626", text_anchor="middle")
                tb_svg = el("rect", x=432, y=22, width=182, height=386, fill="#ffffff", stroke="#1e3a8a", stroke_width="1.3") + el("rect", x=432, y=22, width=182, height=26, fill="#eff6ff", stroke="#1e3a8a", stroke_width="1") + tx(438, 32, "LIFT SCHEME NAME", font_size="6.5", font_weight="bold", fill="#475569") + tx(438, 43, f"{'STEEL' if is_steel else 'CONC'} {int(sw*10)}.{int(sd*10)}.{int(cab_w*10)}.{int(cab_d*10)}", font_size="8.2", font_weight="bold", fill="#0f172a") + el("line", x=432, y1=72, x2=614, y2=72, stroke="#1e3a8a", stroke_width="0.9") + el("line", x1=515, y1=48, x2=515, y2=72, stroke="#1e3a8a", stroke_width="0.9") + tx(438, 58, "DATE", font_size="6", fill="#475569") + tx(438, 68, datetime.now().strftime("%d/%m/%Y"), font_size="7.5", font_weight="bold", fill="#0f172a") + tx(520, 58, "CODE", font_size="6", fill="#475569") + tx(520, 68, "SBC 1101", font_size="7.5", font_weight="bold", fill="#0f172a") + el("line", x=432, y1=94, x2=614, y2=94, stroke="#1e3a8a", stroke_width="0.8") + tx(438, 86, f"SHAFT: {int(sw*10)}x{int(sd*10)} mm | {speed}", font_size="7.2", font_weight="bold", fill="#0284c7") + el("line", x=432, y1=116, x2=614, y2=116, stroke="#1e3a8a", stroke_width="0.8") + tx(438, 108, f"ROPING: {'2:1 Underslung' if '2:1' in m_type else '1:1 Direct'}", font_size="7.2", font_weight="bold", fill="#0f172a") + el("line", x=432, y1=138, x2=614, y2=138, stroke="#1e3a8a", stroke_width="0.8") + tx(438, 130, f"DOOR: {'Central' if 'وسطي' in dtype else 'Telescopic'} {int(door_op*10)} ({'90°' if is_90 else ('180°' if is_180 else '0°')})", font_size="7.0", font_weight="bold", fill="#0f172a") + el("line", x=432, y1=160, x2=614, y2=160, stroke="#1e3a8a", stroke_width="0.8") + tx(438, 152, f"PIT REACTION: R1≈{int((load*2.4+950)*9.81/1000)} kN", font_size="7.2", font_weight="bold", fill="#0f172a") + el("line", x=432, y1=202, x2=614, y2=202, stroke="#1e3a8a", stroke_width="0.9") + el("line", x1=502, y1=160, x2=502, y2=202, stroke="#1e3a8a", stroke_width="0.8") + el("line", x1=568, y1=160, x2=568, y2=202, stroke="#1e3a8a", stroke_width="0.8") + tx(436, 170, "CAR RAIL", font_size="6", fill="#475569") + tx(436, 182, car_rail.split()[0], font_size="7.5", font_weight="bold", fill="#0f172a") + tx(436, 194, car_rail.split()[1], font_size="6.5", fill="#0284c7") + tx(506, 170, "CW RAIL", font_size="6", fill="#475569") + tx(506, 182, cwt_rail.split()[0], font_size="7.5", font_weight="bold", fill="#0f172a") + tx(506, 194, cwt_rail.split()[1], font_size="6.5", fill="#0284c7") + rail_sec + el("line", x=432, y1=230, x2=614, y2=230, stroke="#1e3a8a", stroke_width="0.8") + el("line", x1=523, y1=202, x2=523, y2=230, stroke="#1e3a8a", stroke_width="0.8") + tx(438, 212, "PULLY Ø", font_size="6", fill="#475569") + tx(438, 224, pully_dia, font_size="7.5", font_weight="bold", fill="#dc2626") + tx(528, 212, "CAPACITY", font_size="6", fill="#475569") + tx(528, 224, f"{int(load)} KG ({prs}P)", font_size="7.5", font_weight="bold", fill="#059669") + el("line", x=432, y1=258, x2=614, y2=258, stroke="#1e3a8a", stroke_width="0.8") + el("line", x1=523, y1=230, x2=523, y2=258, stroke="#1e3a8a", stroke_width="0.8") + tx(438, 240, "OVER HEAD", font_size="6", fill="#475569") + tx(438, 252, f"{int(oh_cm*10)} mm", font_size="7.5", font_weight="bold", fill="#0f172a") + tx(528, 240, "PIT", font_size="6", fill="#475569") + tx(528, 252, f"{int(pit_cm*10)} mm", font_size="7.5", font_weight="bold", fill="#0f172a") + el("rect", x=468, y=270, width=110, height=44, rx=6, fill="none", stroke="#1e3a8a", stroke_width="1.5") + tx(523, 291, "ELEVATION", font_size="12", font_weight="900", fill="#1e3a8a", text_anchor="middle") + tx(523, 306, "TECH", font_size="10", font_weight="800", fill="#0284c7", text_anchor="middle") + el("line", x=432, y1=328, x2=614, y2=328, stroke="#1e3a8a", stroke_width="0.8") + el("line", x1=432, y1=362, x2=614, y2=362, stroke="#1e3a8a", stroke_width="0.8") + el("line", x1=523, y1=328, x2=523, y2=362, stroke="#1e3a8a", stroke_width="0.8") + tx(438, 339, "Approved by", font_size="6", fill="#475569") + tx(438, 354, "Eng. Bahaa", font_size="7.5", font_weight="bold", fill="#0f172a") + tx(528, 339, "Designed by", font_size="6", fill="#475569") + tx(528, 354, "Eng. Bahaa", font_size="7.5", font_weight="bold", fill="#0f172a") + tx(523, 380, "Elevation Tech Platform", font_size="8.5", font_weight="bold", fill="#1e3a8a", text_anchor="middle") + tx(523, 395, "Riyadh • Saudi Arabia • SBC 1101", font_size="6.5", fill="#475569", text_anchor="middle")

                cab_box = el("rect", x=cx, y=cy, width=cw_px, height=cd_px, fill="#ffffff", fill_opacity="0.7", stroke="#0f172a", stroke_width="1.4") + el("rect", x=cx+3.5, y=cy+3.5, width=cw_px-7, height=cd_px-7, fill="none", stroke="#475569", stroke_width="0.6")
                g_plan = tag("g", walls_svg + cl_svg + rails_svg + cwt_svg + cab_box + d_front + d_extra + dim_svg, transform=f"translate({228-(ox+W/2)},{215-(oy+D/2)})")
                inner_cad = defs_cad + el("rect", x=12, y=10, width=616, height=410, fill="none", stroke="#1e3a8a", stroke_width="1.5") + el("rect", x=26, y=22, width=588, height=386, fill="none", stroke="#1e3a8a", stroke_width="1") + grid_svg + tb_svg + g_plan
                svg_cad = tag("div", tag("svg", inner_cad, viewBox="0 0 640 430", style="width:100%;max-width:680px;height:auto;font-family:sans-serif;background:#ffffff;border:1px solid #94a3b8;"), style="margin-top:10px;text-align:center;padding:8px;direction:ltr;")
                fl_h, pit_h, oh_h = 135, 75, 125
                y_top = 115 if "MR (" in m_type else 60
                y_fl_top = y_top + oh_h
                y_fl_g = y_fl_top + (stops - 1) * fl_h
                y_pit_bot = y_fl_g + pit_h
                H_tot = y_pit_bot + 75
                sx_3d, sw_3d = 175, 195
                cab_3d_w, cab_3d_h = 108, 92
                cab_3d_x = sx_3d + (sw_3d - cab_3d_w) / 2
                cab_3d_y = y_fl_top - cab_3d_h - 6
                cwt_3d_x, cwt_3d_w, cwt_3d_h = sx_3d + 14, 18, 86
                cwt_3d_y = y_fl_top + 28
                g1 = tag("linearGradient", el("stop", offset="0%", stop_color="#e2e8f0") + el("stop", offset="50%", stop_color="#f8fafc") + el("stop", offset="100%", stop_color="#cbd5e1"), id="shaftGrad", x1="0%", y1="0%", x2="100%", y2="0%")
                g2 = tag("linearGradient", el("stop", offset="0%", stop_color="#1e3a8a") + el("stop", offset="100%", stop_color="#0284c7"), id="cabGrad", x1="0%", y1="0%", x2="100%", y2="100%")
                g3 = tag("linearGradient", el("stop", offset="0%", stop_color="#334155") + el("stop", offset="100%", stop_color="#64748b"), id="cwtGrad", x1="0%", y1="0%", x2="100%", y2="0%")
                defs_3d = tag("defs", g1 + g2 + g3)

                if "MR (" in m_type:
                    mr_svg = el("rect", x=sx_3d-28, y=22, width=sw_3d+56, height=y_top-22, fill="#f1f5f9", stroke="#334155", stroke_width="2") + el("rect", x=sx_3d+30, y=y_top-14, width=sw_3d-60, height=14, fill="#475569") + el("rect", x=sx_3d+42, y=y_top-46, width=48, height=32, rx=4, fill="#0f172a") + el("circle", cx=sx_3d+112, cy=y_top-32, r=18, fill="#0284c7", stroke="#0f172a", stroke_width="2.5") + tx(sx_3d+sw_3d/2, 42, "غرفة الماكينات (Machine Room)", font_size="10", font_weight="bold", fill="#0f172a", text_anchor="middle")
                else:
                    mr_svg = el("rect", x=sx_3d+sw_3d-44, y=y_top+14, width=32, height=28, rx=4, fill="#0f172a") + el("circle", cx=sx_3d+sw_3d-28, cy=y_top+28, r=13, fill="#0284c7", stroke="#ffffff", stroke_width="1.5") + tx(sx_3d+sw_3d-12, y_top+55, "ماكينة GMR بدون غرفة", font_size="8.5", font_weight="bold", fill="#0284c7", text_anchor="end")

                shaft_3d = el("rect", x=sx_3d-14, y=y_top-12, width=sw_3d+28, height=(y_pit_bot-y_top+24), rx=4, fill="#94a3b8", stroke="#334155", stroke_width="1.5") + el("rect", x=sx_3d, y=y_top, width=sw_3d, height=(y_pit_bot-y_top), fill="url(#shaftGrad)", stroke="#475569", stroke_width="1.5") + el("line", x1=cwt_3d_x+cwt_3d_w/2, y1=y_top+6, x2=cwt_3d_x+cwt_3d_w/2, y2=y_pit_bot-4, stroke="#475569", stroke_width="2.5") + el("line", x1=cab_3d_x+12, y1=y_top+6, x2=cab_3d_x+12, y2=y_pit_bot-4, stroke="#64748b", stroke_width="2.5") + el("line", x1=cab_3d_x+cab_3d_w-12, y1=y_top+6, x2=cab_3d_x+cab_3d_w-12, y2=y_pit_bot-4, stroke="#64748b", stroke_width="2.5")
                floors_3d = ""
                for i in range(stops):
                    yf = y_fl_g - i * fl_h
                    lbl_f = "G" if i == 0 else f"F{i}"
                    floors_3d += el("rect", x=sx_3d+sw_3d+14, y=yf-6, width=105, height=12, fill="#cbd5e1", stroke="#64748b", stroke_width="1") + el("rect", x=sx_3d+sw_3d-2, y=yf-68, width=16, height=68, fill="#e2e8f0", stroke="#0284c7", stroke_width="1.5") + tx(sx_3d+sw_3d+68, yf-14, f"الدور {lbl_f}", font_size="10.5", font_weight="bold", fill="#1e293b", text_anchor="middle")
                    if i < stops - 1:
                        floors_3d += dim_v(yf-fl_h, yf, sx_3d+sw_3d+126, "H (ارتفاع الدور)", "#64748b", 12)

                pit_3d = el("rect", x=sx_3d, y=y_fl_g, width=sw_3d, height=pit_h, fill="#fef2f2", fill_opacity="0.65") + el("line", x1=sx_3d, y1=y_fl_g, x2=sx_3d+sw_3d, y2=y_fl_g, stroke="#dc2626", stroke_width="1.2", stroke_dasharray="5,3") + el("rect", x=cwt_3d_x+2, y=y_pit_bot-22, width=14, height=22, fill="#f59e0b", stroke="#b45309", stroke_width="1") + el("rect", x=cab_3d_x+cab_3d_w/2-9, y=y_pit_bot-26, width=18, height=26, fill="#f59e0b", stroke="#b45309", stroke_width="1") + tx(sx_3d+sw_3d/2, y_pit_bot-8, "مخمدات الحفرة (Buffers)", font_size="8.5", font_weight="bold", fill="#991b1b", text_anchor="middle")
                ropes_3d = el("line", x1=cwt_3d_x+cwt_3d_w/2, y1=y_top+28, x2=cwt_3d_x+cwt_3d_w/2, y2=cwt_3d_y, stroke="#0f172a", stroke_width="1.5") + el("line", x1=cab_3d_x+cab_3d_w/2, y1=y_top+28, x2=cab_3d_x+cab_3d_w/2, y2=cab_3d_y, stroke="#0f172a", stroke_width="1.5") + el("line", x1=cwt_3d_x+cwt_3d_w/2, y1=y_top+28, x2=cab_3d_x+cab_3d_w/2, y2=y_top+28, stroke="#0f172a", stroke_width="1.5")
                cwt_3d = el("rect", x=cwt_3d_x, y=cwt_3d_y, width=cwt_3d_w, height=cwt_3d_h, rx=2, fill="url(#cwtGrad)", stroke="#0f172a", stroke_width="1.2") + tx(cwt_3d_x+cwt_3d_w/2, cwt_3d_y+cwt_3d_h/2, "CWT", font_size="8", font_weight="bold", fill="#ffffff", transform=f"rotate(-90,{cwt_3d_x+cwt_3d_w/2},{cwt_3d_y+cwt_3d_h/2})", text_anchor="middle")
                cab_3d = el("rect", x=cab_3d_x-4, y=cab_3d_y-6, width=cab_3d_w+8, height=cab_3d_h+12, rx=3, fill="none", stroke="#0f172a", stroke_width="2") + el("rect", x=cab_3d_x, y=cab_3d_y, width=cab_3d_w, height=cab_3d_h, rx=2, fill="url(#cabGrad)", stroke="#ffffff", stroke_width="1") + el("rect", x=cab_3d_x+16, y=cab_3d_y+14, width=cab_3d_w-32, height=cab_3d_h-18, fill="#e0f2fe", fill_opacity="0.25", stroke="#bae6fd", stroke_width="1") + tx(cab_3d_x+cab_3d_w/2, cab_3d_y+cab_3d_h/2-4, f"{int(load)} KG", font_size="11", font_weight="bold", fill="#ffffff", text_anchor="middle") + tx(cab_3d_x+cab_3d_w/2, cab_3d_y+cab_3d_h/2+11, f"{int(cab_w)}×{int(cab_d)} cm", font_size="9", fill="#e0f2fe", text_anchor="middle")
                dims_3d = dim_v(y_top, y_fl_top, sx_3d-36, f"OH = {int(oh_cm)} cm", "#0284c7", -12) + dim_v(y_fl_top, y_fl_g, sx_3d-36, f"Travel ({stops} Stops)", "#0f172a", -12) + dim_v(y_fl_g, y_pit_bot, sx_3d-36, f"Pit = {int(pit_cm)} cm", "#dc2626", -12) + dim_h(sx_3d, sx_3d+sw_3d, y_pit_bot+26, f"عرض البئر = {int(sw)} سم", "#0f172a", y_pit_bot+42)
                inner_3d = defs_3d + shaft_3d + mr_svg + pit_3d + floors_3d + ropes_3d + cwt_3d + cab_3d + dims_3d
                svg_3d = tag("div", tag("div", "🏗️ المقطع الرأسي الهندسي للبئر (Elevation Section A-A)", style="font-weight:bold;color:#0f172a;margin-bottom:6px;font-size:14px;direction:rtl;") + tag("svg", inner_3d, viewBox=f"0 0 540 {int(H_tot)}", style="width:100%;max-width:560px;height:auto;font-family:sans-serif;"), style="margin-top:14px;text-align:center;background:#ffffff;padding:12px;border-radius:14px;border:1px solid #cbd5e1;direction:ltr;")
                spec_tbl = f"""<table style="width:100%;border-collapse:collapse;font-size:13px;margin:10px 0;">
                <tr style="background:#1e3a8a;color:#fff;"><th style="padding:8px;border:1px solid #cbd5e1;text-align:right;">البند الهندسي</th><th style="padding:8px;border:1px solid #cbd5e1;text-align:right;">القيمة المعتمدة</th><th style="padding:8px;border:1px solid #cbd5e1;text-align:right;">البند الهندسي</th><th style="padding:8px;border:1px solid #cbd5e1;text-align:right;">القيمة المعتمدة</th></tr>
                <tr><td style="padding:7px;border:1px solid #cbd5e1;"><b>اسم العميل / المشروع</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{proj_client}</td><td style="padding:7px;border:1px solid #cbd5e1;"><b>عنوان المشروع</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{proj_loc}</td></tr>
                <tr style="background:#f8fafc;"><td style="padding:7px;border:1px solid #cbd5e1;"><b>أبعاد البئر الصافية</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{sw} × {sd} سم</td><td style="padding:7px;border:1px solid #cbd5e1;"><b>أبعاد الكابينة الصافية</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{int(cab_w)} × {int(cab_d)} سم</td></tr>
                <tr><td style="padding:7px;border:1px solid #cbd5e1;"><b>الحمولة والسعة</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{load} كجم ({prs} أشخاص)</td><td style="padding:7px;border:1px solid #cbd5e1;"><b>عدد الوقفات والسرعة</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{stops} وقفات | {speed}</td></tr>
                <tr style="background:#f8fafc;"><td style="padding:7px;border:1px solid #cbd5e1;"><b>نظام الجر والماكينة</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{m_type}</td><td style="padding:7px;border:1px solid #cbd5e1;"><b>نوع وفتحة الباب</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{dtype} ({door_op} سم)</td></tr>
                <tr><td style="padding:7px;border:1px solid #cbd5e1;"><b>سكك الكابينة / الثقل</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{car_rail} / {cwt_rail}</td><td style="padding:7px;border:1px solid #cbd5e1;"><b>الحفرة (Pit) / العلوي (OH)</b></td><td style="padding:7px;border:1px solid #cbd5e1;">{pit_cm} سم / {oh_cm} سم</td></tr>
                </table>"""
                intro_cad = tag("p", f"تتشرف شركة <b>Elevation Tech</b> بتقديم التقرير الهندسي والمخطط التنفيذي (Shop Drawing) لمشروع <b>({proj_client})</b> — <b>({proj_loc})</b>، والمصمم طبقاً لاشتراطات كود البناء السعودي <b>(SBC 1101)</b> والكود الأوروبي <b>(EN 81-20)</b>.", style="background:#f8fafc;border-right:4px solid #0284c7;padding:10px 14px;border-radius:8px;font-size:13px;color:#1e293b;")
                p2_cad = tag("div", svg_cad, style="page-break-before:always; break-before:page; padding-top:8px;")
                p3_sec = tag("div", svg_3d, style="page-break-before:always; break-before:page; padding-top:8px;")
                render_report_card("المخطط التنفيذي والمواصفات الفنية للبئر", {"العميل / المشروع": proj_client, "عنوان المشروع": proj_loc, "هيكل البئر": shaft_mat}, intro_cad + spec_tbl + p2_cad + p3_sec, "sig_cad")
                
                
                
                
with t2:
    st.subheader("🛠️ نموذج تقرير الصيانة الدورية للمصاعد")
    m1, m2, m3 = st.columns(3)
    m_client = m1.text_input("اسم العميل / المبنى:", key="m_cli")
    m_loc = m2.text_input("المدينة / الحي (مثال: الرياض - السويدي):", "الرياض", key="m_loc")
    m_type_v = m3.selectbox("نوع الزيارة:", ["صيانة وقائية شهرية", "بلاغ عطل طارئ", "فحص ما قبل التسليم"], key="m_tv")
    chk1, chk2, chk3 = st.columns(3)
    c_mach = chk1.checkbox("فحص الماكينة والفرامل ومستوى الزيت", True)
    c_ropes = chk2.checkbox("فحص حبال الجر ومنظم السرعة (Governor)", True)
    c_doors = chk3.checkbox("فحص كوالين وأمان الأبواب (Photocell)", True)
    m_notes = st.text_area("ملاحظات الفني والتوصيات:", "تمت الصيانة والتشحيم واختبار دوائر الأمان والمصعد يعمل بكفاءة تامة.", key="m_nt")
    if st.button("إصدار تقرير الصيانة المعتمد 📄", key="btn_m"):
        items_m = tag("ul",
            tag("li", tag("b", "الماكينة والفرامل: ") + ("✅ سليم ومطابق" if c_mach else "⚠️ يحتاج مراجعة"))
            + tag("li", tag("b", "حبال الجر ومنظم السرعة: ") + ("✅ سليم ومطابق" if c_ropes else "⚠️ يحتاج مراجعة"))
            + tag("li", tag("b", "الأبواب ودوائر الأمان: ") + ("✅ سليم ومطابق" if c_doors else "⚠️ يحتاج مراجعة"))
            + tag("li", tag("b", "تقرير الفني: ") + m_notes),
            style="line-height:1.9;color:#1e293b;font-size:13.5px;"
        )
        render_report_card("تقرير الصيانة الدورية للمصاعد", {"العميل": m_client or "غير محدد", "الموقع": m_loc, "نوع الزيارة": m_type_v}, items_m, "sig_maint")

with t3:
    st.subheader("🔍 نموذج تقرير المعاينة الفنية للموقع والبئر")
    s1, s2, s3 = st.columns(3)
    s_client = s1.text_input("اسم العميل / المالك:", key="s_cli")
    s_loc = s2.text_input("موقع المشروع:", "الرياض", key="s_loc")
    s_power = s3.selectbox("التغذية الكهربائية المتوفرة:", ["3 فاز - 380V / 60Hz", "3 فاز - 220V / 60Hz", "تحت التأسيس"], key="s_pw")
    s4, s5, s6 = st.columns(3)
    s_sw = s4.number_input("عرض البئر الفعلي بالطبيعة (سم):", 100, 450, 180, key="s_sw")
    s_sd = s5.number_input("عمق البئر الفعلي بالطبيعة (سم):", 100, 450, 180, key="s_sd")
    s_plumb = s6.selectbox("حالة شاقولية البئر والخرسانة:", ["ممتازة وجاهزة للتركيب", "تحتاج تكسير/تعديل بسيط", "تحتاج تدعيم هيكل حديدي"], key="s_pl")
    s_notes = st.text_area("ملاحظات المهندس المعاين:", "تم رفع المقاسات الفعلية للبئر والحفرة والارتفاع العلوي.", key="s_nt")
    if st.button("اعتماد تقرير المعاينة الفنية 📋", key="btn_s"):
        body_s = tag("div",
            tag("p", tag("b", "• المقاسات المرفوعة من الموقع: ") + f"{s_sw} × {s_sd} سم")
            + tag("p", tag("b", "• التغذية الكهربائية: ") + s_power)
            + tag("p", tag("b", "• حالة البئر الإنشائية: ") + s_plumb)
            + tag("p", tag("b", "• ملاحظات المعاينة: ") + s_notes),
            style="line-height:1.8;color:#1e293b;font-size:13.5px;"
        )
        render_report_card("تقرير المعاينة الفنية ورفع المقاسات", {"العميل": s_client or "غير محدد", "الموقع": s_loc, "الكود المرجعي": "SBC 1101"}, body_s, "sig_survey")

with t4:
    st.subheader("💰 إصدار عرض سعر فني ومالي (Quotation)")
    q1, q2, q3 = st.columns(3)
    q_client = q1.text_input("السادة / العميل:", key="q_cli")
    q_origin = q2.selectbox("بلد المنشأ للماكينة والكنترول:", ["إيطالي (Sicor / Montanari + Vega)", "ألماني (Ziehl-Abegg)", "تركي / صيني مواصفات أوروبية"], key="q_or")
    q_stops = q3.number_input("عدد الوقفات:", 2, 30, 4, key="q_st")
    q4, q5, q6 = st.columns(3)
    q_load = q4.selectbox("الحمولة:", ["450 كجم (6 أشخاص)", "630 كجم (8 أشخاص)", "800 كجم (10 أشخاص)", "1000 كجم (13 شخص)"], key="q_ld")
    q_price = q5.number_input("السعر الإجمالي قبل الضريبة (ريال سعودي):", 20000, 500000, 65000, 1000, key="q_pr")
    q_warr = q6.selectbox("الضمان والصيانة المجانية:", ["سنتان شاملة قطع الغيار + سنة صيانة مجانية", "5 سنوات على الماكينة + سنة صيانة مجانية"], key="q_wr")
    if st.button("إصدار عرض السعر الرسمي 💼", key="btn_q"):
        vat = round(q_price * 0.15, 2)
        tot_vat = round(q_price + vat, 2)
        st_th = "padding:8px;border:1px solid #cbd5e1;"
        st_td = "padding:8px;border:1px solid #cbd5e1;"
        rows_q = (
            tag("tr", tag("th", "البند / المواصفة الفنية", style=st_th) + tag("th", "التفاصيل المعتمدة", style=st_th), style="background:#1e3a8a;color:white;")
            + tag("tr", tag("td", "نظام التشغيل والمنشأ", style=st_td) + tag("td", q_origin, style=st_td))
            + tag("tr", tag("td", "الحمولة وعدد الوقفات", style=st_td) + tag("td", f"{q_load} — {q_stops} وقفات", style=st_td))
            + tag("tr", tag("td", "الضمان والصيانة", style=st_td) + tag("td", q_warr, style=st_td))
            + tag("tr", tag("td", "المبلغ قبل الضريبة", style=st_td) + tag("td", tag("b", f"{q_price:,.2f} ريال سعودي"), style=st_td))
            + tag("tr", tag("td", "ضريبة القيمة المضافة (15%)", style=st_td) + tag("td", f"{vat:,.2f} ريال سعودي", style=st_td))
            + tag("tr", tag("td", tag("b", "الإجمالي شامل الضريبة (SAR)"), style=st_td) + tag("td", tag("b", f"{tot_vat:,.2f} ريال سعودي"), style=st_td), style="background:#eff6ff;color:#1e3a8a;")
        )
        body_q = tag("table", rows_q, style="width:100%;border-collapse:collapse;font-size:13px;text-align:right;")
        render_report_card("عرض سعر توريد وتركيب مصعد كهربائي", {"العميل": q_client or "غير محدد", "العملة": "ريال سعودي (SAR)", "صلاحية العرض": "15 يوماً من تاريخه"}, body_q, "sig_quote")
      
