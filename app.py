import streamlit as st
import json
import os
import uuid
from datetime import datetime, timedelta
from io import BytesIO

import qrcode

# ------------------------------------------------------------
# School Table Booking System
# Run: streamlit run app.py
# ------------------------------------------------------------

st.set_page_config(
    page_title="School Table Booking",
    page_icon="🍽️",
    layout="wide",
    initial_sidebar_state="expanded",
)

DATA_FILE = "bookings.json"
CHECKIN_MINUTES = 5

# แก้ไขรายการโต๊ะได้จากส่วนนี้
TABLES = [
    {"id": "A-01", "zone": "โซน A", "seats": 4},
    {"id": "A-02", "zone": "โซน A", "seats": 4},
    {"id": "A-03", "zone": "โซน A", "seats": 4},
    {"id": "A-04", "zone": "โซน A", "seats": 4},
    {"id": "A-05", "zone": "โซน A", "seats": 6},
    {"id": "A-06", "zone": "โซน A", "seats": 6},
    {"id": "B-01", "zone": "โซน B", "seats": 4},
    {"id": "B-02", "zone": "โซน B", "seats": 4},
    {"id": "B-03", "zone": "โซน B", "seats": 4},
    {"id": "B-04", "zone": "โซน B", "seats": 4},
    {"id": "B-05", "zone": "โซน B", "seats": 6},
    {"id": "B-06", "zone": "โซน B", "seats": 6},
]

# ---------------------------- Style ----------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Prompt:wght@300;400;500;600;700&display=swap');
html, body, [class*="css"] {
    font-family: 'Prompt', sans-serif;
    color: #172f2b !important;
}
.stApp { background: #f5f8f7; color: #172f2b; }
.stMarkdown, .stMarkdown p, .stMarkdown li, label,
[data-testid="stWidgetLabel"], [data-testid="stCaptionContainer"] p {
    color: #243b36 !important;
}
.stCaption, small, [data-testid="stCaptionContainer"] {
    color: #526761 !important;
}
input, textarea, [data-baseweb="select"] > div {
    color: #172f2b !important;
}
div[data-testid="stRadio"] label, div[data-testid="stCheckbox"] label {
    color: #243b36 !important;
}
.block-container { padding-top: 1.5rem; padding-bottom: 2rem; max-width: 1250px; }
.hero {
    background: linear-gradient(115deg, #d8f3ed 0%, #eef8f4 55%, #fff3df 100%);
    border: 1px solid #dcece6; border-radius: 22px; padding: 24px 28px;
    margin-bottom: 18px;
}
.hero h1 { color: #174c48; font-size: 30px; margin: 0 0 5px 0; }
.hero p { color: #365b53 !important; margin: 0; }
.metric {
    background: white; border: 1px solid #e4eeea; border-radius: 16px;
    padding: 15px 17px; min-height: 95px;
}
.metric .num { font-size: 28px; font-weight: 700; color: #174c48; }
.metric .lbl { color: #405a53 !important; font-size: 13px; }
.table-card {
    border-radius: 16px; padding: 14px 10px; text-align: center;
    border: 1px solid #e2eae6; margin-bottom: 8px; background: white;
}
.table-card .table-name { font-size: 18px; font-weight: 700; color: #234b45; }
.table-card .table-info { font-size: 12px; color: #435b54 !important; }
.status-pill { display:inline-block; padding:3px 10px; border-radius:20px; font-size:12px; font-weight:600; }
.available { background:#dcf5e7; color:#187345; }
.reserved { background:#fff0c9; color:#966600; }
.occupied { background:#ffe0df; color:#b43e3b; }
.small-note { color:#435b54 !important; font-size:12px; }
div[data-testid="stSidebar"] { background: #edf6f2; }
div.stButton > button {
    border-radius: 12px; border: 1px solid #b8cbc4; min-height: 42px;
    font-weight: 600; color: #173f38 !important; background: #e5f1ed;
}
div.stButton > button:hover {
    color: #123c35 !important; border-color: #287c70;
}
[data-testid="stAlert"] p { color: #243b36 !important; }
[data-testid="stExpander"] summary, [data-testid="stExpander"] p {
    color: #243b36 !important;
}
div.stButton > button[kind="primary"] { background: #287c70; }
div.stButton > button[kind="primary"]:hover { background: #1d655b; }

/* ปรับแถบเมนูแท็บให้เป็นสีพาสเทลและตัวอักษรไม่เข้มเกินไป */
[data-baseweb="tab-list"] {
    background: #eaf3ef;
    border-radius: 14px;
    padding: 6px;
    gap: 6px;
}
[data-baseweb="tab"] {
    background: #f4f8f6;
    border-radius: 10px;
    padding: 10px 16px;
    color: #58736b !important;
    border: 1px solid transparent;
}
[data-baseweb="tab"] p {
    color: #58736b !important;
    font-weight: 500 !important;
}
[data-baseweb="tab"][aria-selected="true"] {
    background: #cfe8df !important;
    border: 1px solid #b9d9ce !important;
}
[data-baseweb="tab"][aria-selected="true"] p {
    color: #315f53 !important;
    font-weight: 600 !important;
}
[data-baseweb="tab"]:hover {
    background: #dfefe8 !important;
}


/* ปรับแถบด้านซ้าย (Sidebar) ที่วงไว้ ให้เป็นโทนสว่างและอ่านข้อความได้ชัด */
[data-testid="stSidebar"] {
    background: #eaf4f0 !important;
    border-right: 1px solid #d5e6df !important;
}
[data-testid="stSidebar"] > div:first-child {
    background: #eaf4f0 !important;
}
[data-testid="stSidebar"] * {
    color: #42665d !important;
}
[data-testid="stSidebar"] h1,
[data-testid="stSidebar"] h2,
[data-testid="stSidebar"] h3,
[data-testid="stSidebar"] strong {
    color: #31584f !important;
}
[data-testid="stSidebar"] input,
[data-testid="stSidebar"] textarea,
[data-testid="stSidebar"] [data-baseweb="input"] > div {
    background: #ffffff !important;
    color: #29483f !important;
    border-color: #c9ddd5 !important;
}
[data-testid="stSidebar"] input::placeholder {
    color: #879c94 !important;
}
[data-testid="stSidebar"] button {
    color: #ffffff !important;
}
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: #42665d !important;
}

</style>
""", unsafe_allow_html=True)

# ---------------------------- Data ----------------------------
def load_bookings():
    if not os.path.exists(DATA_FILE):
        return []
    try:
        with open(DATA_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, OSError):
        return []

def save_bookings(bookings):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(bookings, f, ensure_ascii=False, indent=2)

def now_iso():
    return datetime.now().isoformat(timespec="seconds")

def parse_dt(value):
    return datetime.fromisoformat(value)

def expire_unchecked_bookings(bookings):
    now = datetime.now()
    changed = False
    for booking in bookings:
        if booking["status"] == "reserved":
            deadline = parse_dt(booking["reserved_at"]) + timedelta(minutes=CHECKIN_MINUTES)
            if now > deadline:
                booking["status"] = "cancelled"
                booking["cancel_reason"] = "ไม่เช็กอินภายใน 5 นาที"
                booking["updated_at"] = now_iso()
                changed = True
    if changed:
        save_bookings(bookings)
    return bookings

def active_booking_for_table(bookings, table_id):
    for b in bookings:
        if b["table_id"] == table_id and b["status"] in ("reserved", "occupied"):
            return b
    return None

def status_for_table(bookings, table_id):
    b = active_booking_for_table(bookings, table_id)
    if not b:
        return "available", None
    return ("reserved" if b["status"] == "reserved" else "occupied"), b

def make_qr(token):
    qr = qrcode.QRCode(box_size=8, border=2)
    qr.add_data(token)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#174c48", back_color="white")
    output = BytesIO()
    img.save(output, format="PNG")
    return output.getvalue()

def get_booking(bookings, token):
    return next((b for b in bookings if b["token"] == token), None)

def decode_qr_image(uploaded_file):
    """Optional camera/image QR decoder. Returns token or None."""
    try:
        import cv2
        import numpy as np
        file_bytes = np.frombuffer(uploaded_file.getvalue(), np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        detector = cv2.QRCodeDetector()
        value, points, _ = detector.detectAndDecode(image)
        return value.strip() if value else None
    except Exception:
        return None

bookings = expire_unchecked_bookings(load_bookings())

# ---------------------------- Session ----------------------------
if "student_id" not in st.session_state:
    st.session_state.student_id = ""
if "student_name" not in st.session_state:
    st.session_state.student_name = ""
if "selected_table" not in st.session_state:
    st.session_state.selected_table = None
if "notice" not in st.session_state:
    st.session_state.notice = None

# ---------------------------- Sidebar ----------------------------
with st.sidebar:
    st.markdown("## 🍽️ School Table")
    st.caption("ระบบจองโต๊ะอาหารภายในโรงเรียน")
    st.divider()
    if st.session_state.student_id:
        st.success(f"เข้าสู่ระบบแล้ว\n\n{st.session_state.student_name}")
        st.caption(f"รหัส: {st.session_state.student_id}")
        if st.button("ออกจากระบบ", use_container_width=True):
            st.session_state.student_id = ""
            st.session_state.student_name = ""
            st.session_state.selected_table = None
            st.rerun()
    else:
        st.markdown("### 👋 เข้าสู่ระบบ")
        sid = st.text_input("รหัสนักเรียน", placeholder="เช่น 12345")
        sname = st.text_input("ชื่อ-นามสกุล", placeholder="กรอกชื่อผู้จอง")
        if st.button("เข้าสู่ระบบ", type="primary", use_container_width=True):
            if sid.strip() and sname.strip():
                st.session_state.student_id = sid.strip()
                st.session_state.student_name = sname.strip()
                st.rerun()
            else:
                st.warning("กรุณากรอกรหัสนักเรียนและชื่อให้ครบถ้วน")
    st.divider()
    st.markdown("**สัญลักษณ์สถานะโต๊ะ**")
    st.markdown("🟢 ว่าง")
    st.markdown("🟡 จองแล้ว (รอเช็กอิน)")
    st.markdown("🔴 กำลังใช้งาน")
    st.caption("การจองจะหมดอายุหากไม่เช็กอินภายใน 5 นาที")

# ---------------------------- Header ----------------------------
st.markdown("""
<div class="hero">
  <h1>🍱 ระบบจองโต๊ะอาหารในโรงเรียน</h1>
  <p>เลือกโต๊ะที่ว่าง จองล่วงหน้า และยืนยันการเข้าใช้งานด้วย QR Code</p>
</div>
""", unsafe_allow_html=True)

if st.session_state.notice:
    st.info(st.session_state.notice)
    st.session_state.notice = None

# ---------------------------- Metrics ----------------------------
counts = {"available": 0, "reserved": 0, "occupied": 0}
for table in TABLES:
    state, _ = status_for_table(bookings, table["id"])
    counts[state] += 1

m1, m2, m3, m4 = st.columns(4)
for col, number, label, emoji in [
    (m1, len(TABLES), "โต๊ะทั้งหมด", "🪑"),
    (m2, counts["available"], "โต๊ะว่าง", "🟢"),
    (m3, counts["reserved"], "รอเช็กอิน", "🟡"),
    (m4, counts["occupied"], "กำลังใช้งาน", "🔴"),
]:
    with col:
        st.markdown(f'<div class="metric"><div class="num">{emoji} {number}</div><div class="lbl">{label}</div></div>', unsafe_allow_html=True)

st.write("")

tab_map, tab_book, tab_check, tab_history = st.tabs([
    "🗺️ ผังโต๊ะอาหาร", "📝 จองโต๊ะ", "📷 Check-in / Check-out", "📋 การจองของฉัน"
])

# ---------------------------- Tab 1: Map ----------------------------
with tab_map:
    st.subheader("ผังแสดงสถานะโต๊ะอาหาร")
    st.caption("เลือกดูโต๊ะตามโซน สีของโต๊ะจะแสดงสถานะการใช้งานปัจจุบัน")
    zone = st.segmented_control("เลือกโซน", options=["ทั้งหมด", "โซน A", "โซน B"], default="ทั้งหมด")
    shown_tables = [t for t in TABLES if zone == "ทั้งหมด" or t["zone"] == zone]
    for start in range(0, len(shown_tables), 3):
        cols = st.columns(3)
        for col, table in zip(cols, shown_tables[start:start+3]):
            state, booking = status_for_table(bookings, table["id"])
            if state == "available":
                emoji, label, css = "🟢", "ว่าง", "available"
            elif state == "reserved":
                emoji, label, css = "🟡", "จองแล้ว", "reserved"
            else:
                emoji, label, css = "🔴", "กำลังใช้งาน", "occupied"
            with col:
                st.markdown(
                    f'<div class="table-card"><div style="font-size:25px">🪑</div>'
                    f'<div class="table-name">{table["id"]}</div>'
                    f'<div class="table-info">{table["zone"]} • {table["seats"]} ที่นั่ง</div>'
                    f'<div style="margin-top:8px"><span class="status-pill {css}">{emoji} {label}</span></div></div>',
                    unsafe_allow_html=True
                )
                if booking:
                    st.caption(f"ผู้จอง: {booking['student_name']}")
                else:
                    st.caption("พร้อมให้จอง")

# ---------------------------- Tab 2: Booking ----------------------------
with tab_book:
    st.subheader("📝 จองโต๊ะอาหาร")
    if not st.session_state.student_id:
        st.warning("กรุณาเข้าสู่ระบบด้วยรหัสนักเรียนและชื่อทางแถบด้านซ้ายก่อนจองโต๊ะ")
    else:
        st.write(f"ผู้จอง: **{st.session_state.student_name}** ({st.session_state.student_id})")
        available_tables = []
        for t in TABLES:
            state, _ = status_for_table(bookings, t["id"])
            if state == "available":
                available_tables.append(t)

        if not available_tables:
            st.warning("ขณะนี้ไม่มีโต๊ะว่าง กรุณาลองใหม่ภายหลัง")
        else:
            left, right = st.columns([1, 1])
            with left:
                table_options = [f'{t["id"]} — {t["seats"]} ที่นั่ง ({t["zone"]})' for t in available_tables]
                selected_label = st.selectbox("เลือกโต๊ะที่ต้องการ", table_options)
                selected_id = selected_label.split(" — ")[0]
                chosen = next(t for t in available_tables if t["id"] == selected_id)
                people = st.number_input("จำนวนสมาชิกในกลุ่ม", min_value=1, max_value=6, value=2, step=1)
                st.caption(f"โต๊ะ {chosen['id']} รองรับได้สูงสุด {chosen['seats']} คน")
                if people > chosen["seats"]:
                    st.error("จำนวนสมาชิกเกินจำนวนที่นั่งของโต๊ะนี้ กรุณาเลือกโต๊ะอื่น")
                else:
                    st.success(f"เหมาะสำหรับกลุ่ม {people} คน")
                agree = st.checkbox("ยืนยันว่าข้อมูลการจองถูกต้อง")
                if st.button("ยืนยันการจองโต๊ะ", type="primary", use_container_width=True,
                             disabled=(people > chosen["seats"] or not agree)):
                    # ตรวจสอบสถานะอีกครั้งก่อนบันทึก ป้องกันการจองซ้ำ
                    latest = expire_unchecked_bookings(load_bookings())
                    current_state, _ = status_for_table(latest, selected_id)
                    if current_state != "available":
                        st.error("ขออภัย โต๊ะนี้ถูกจองไปแล้ว กรุณาเลือกโต๊ะอื่น")
                    else:
                        token = "SCH-" + uuid.uuid4().hex[:10].upper()
                        new_booking = {
                            "booking_id": "BK-" + uuid.uuid4().hex[:6].upper(),
                            "token": token,
                            "student_id": st.session_state.student_id,
                            "student_name": st.session_state.student_name,
                            "table_id": selected_id,
                            "zone": chosen["zone"],
                            "people": int(people),
                            "reserved_at": now_iso(),
                            "updated_at": now_iso(),
                            "status": "reserved",
                        }
                        latest.append(new_booking)
                        save_bookings(latest)
                        st.session_state.notice = f"จองโต๊ะ {selected_id} สำเร็จ! กรุณาไปที่โต๊ะและเช็กอินภายใน {CHECKIN_MINUTES} นาที"
                        st.rerun()
            with right:
                st.markdown("#### 💡 ขั้นตอนการจอง")
                st.markdown("""
                1. เลือกโต๊ะที่มีสถานะ **ว่าง**
                2. ระบุจำนวนสมาชิกในกลุ่ม
                3. ตรวจสอบข้อมูลและกดยืนยัน
                4. นำ QR Code ไปสแกนที่โต๊ะ
                5. เช็กอินภายใน 5 นาที
                """)
                st.info("ระบบรองรับกลุ่มละ 1–6 คน โดยจำนวนคนต้องไม่เกินจำนวนที่นั่งของโต๊ะ")

# ---------------------------- Tab 3: Check-in/out ----------------------------
with tab_check:
    st.subheader("📷 ยืนยันการเข้าใช้งานและคืนโต๊ะ")
    if not st.session_state.student_id:
        st.warning("กรุณาเข้าสู่ระบบก่อนใช้งาน")
    else:
        my_active = [
            b for b in bookings
            if b["student_id"] == st.session_state.student_id
            and b["status"] in ("reserved", "occupied")
        ]
        if not my_active:
            st.info("คุณยังไม่มีรายการจองที่รอเช็กอินหรือกำลังใช้งาน")
        else:
            selected_booking = st.selectbox(
                "เลือกรายการจอง",
                my_active,
                format_func=lambda b: f'{b["table_id"]} • {b["booking_id"]} • ' +
                    ("รอเช็กอิน" if b["status"] == "reserved" else "กำลังใช้งาน")
            )
            st.markdown(f"**โต๊ะ:** {selected_booking['table_id']}　 **จำนวน:** {selected_booking['people']} คน")
            if selected_booking["status"] == "reserved":
                deadline = parse_dt(selected_booking["reserved_at"]) + timedelta(minutes=CHECKIN_MINUTES)
                remaining = max(0, int((deadline - datetime.now()).total_seconds()))
                st.warning(f"กรุณาเช็กอินภายใน 5 นาทีหลังจอง • เวลาคงเหลือประมาณ {remaining//60}:{remaining%60:02d} นาที")
                st.image(make_qr(selected_booking["token"]), width=210, caption="QR Code สำหรับยืนยันการจอง")
                st.caption("นำ QR Code นี้ไปสแกนที่จุดยืนยัน หรือกรอกรหัส QR ด้านล่าง")
                with st.expander("วิธีเช็กอิน"):
                    st.markdown("**วิธีที่ 1:** ใช้กล้องสแกน QR Code แล้วกดยืนยัน")
                    camera_file = st.camera_input("สแกน QR Code ด้วยกล้อง")
                    scanned = decode_qr_image(camera_file) if camera_file else None
                    if camera_file and not scanned:
                        st.caption("ยังอ่าน QR Code ไม่ได้ สามารถกรอกรหัสด้วยตนเองด้านล่าง")
                    if scanned:
                        st.success("อ่าน QR Code สำเร็จ")
                        st.code(scanned)
                    st.markdown("**วิธีที่ 2:** กรอกรหัสยืนยันจาก QR Code")
                    typed_token = st.text_input("รหัส QR Code", key="checkin_token", placeholder="เช่น SCH-XXXXXXXXXX")
                    token_to_check = scanned or typed_token.strip()
                    if st.button("ยืนยัน Check-in", type="primary", use_container_width=True):
                        latest = expire_unchecked_bookings(load_bookings())
                        target = get_booking(latest, token_to_check)
                        if not target or target["booking_id"] != selected_booking["booking_id"]:
                            st.error("รหัส QR Code ไม่ถูกต้อง")
                        elif target["student_id"] != st.session_state.student_id:
                            st.error("QR Code นี้ไม่ใช่รายการจองของคุณ")
                        elif target["status"] != "reserved":
                            st.error("รายการนี้ไม่อยู่ในสถานะรอเช็กอิน")
                        elif datetime.now() > parse_dt(target["reserved_at"]) + timedelta(minutes=CHECKIN_MINUTES):
                            target["status"] = "cancelled"
                            target["updated_at"] = now_iso()
                            save_bookings(latest)
                            st.error("หมดเวลาเช็กอิน ระบบยกเลิกการจองแล้ว")
                        else:
                            target["status"] = "occupied"
                            target["checked_in_at"] = now_iso()
                            target["updated_at"] = now_iso()
                            save_bookings(latest)
                            st.success(f"Check-in สำเร็จ! โต๊ะ {target['table_id']} พร้อมใช้งาน")
                            st.rerun()
            else:
                st.success("🟢 เช็กอินแล้ว — กำลังใช้งานโต๊ะ")
                st.markdown(f"เวลาเช็กอิน: **{selected_booking.get('checked_in_at', '-') }**")
                st.info("เมื่อรับประทานอาหารเสร็จ กรุณากด Check-out เพื่อคืนโต๊ะให้เพื่อนกลุ่มถัดไป")
                if st.button("🍽️ รับประทานเสร็จแล้ว (Check-out)", type="primary", use_container_width=True):
                    latest = load_bookings()
                    target = next((b for b in latest if b["booking_id"] == selected_booking["booking_id"]), None)
                    if target and target["status"] == "occupied":
                        target["status"] = "completed"
                        target["checked_out_at"] = now_iso()
                        target["updated_at"] = now_iso()
                        save_bookings(latest)
                        st.success("Check-out สำเร็จ ขอบคุณที่ใช้บริการ!")
                        st.rerun()
                    else:
                        st.error("ไม่พบรายการจองหรือรายการนี้ถูกปิดไปแล้ว")

# ---------------------------- Tab 4: History ----------------------------
with tab_history:
    st.subheader("📋 ประวัติการจองของฉัน")
    if not st.session_state.student_id:
        st.warning("กรุณาเข้าสู่ระบบเพื่อดูประวัติการจอง")
    else:
        mine = [b for b in bookings if b["student_id"] == st.session_state.student_id]
        if not mine:
            st.info("ยังไม่มีประวัติการจอง")
        else:
            for b in sorted(mine, key=lambda x: x["reserved_at"], reverse=True):
                status_text = {
                    "reserved": "🟡 รอเช็กอิน",
                    "occupied": "🔴 กำลังใช้งาน",
                    "completed": "✅ เสร็จสิ้น",
                    "cancelled": "⚪ ยกเลิก",
                }.get(b["status"], b["status"])
                with st.container(border=True):
                    c1, c2 = st.columns([3, 1])
                    with c1:
                        st.markdown(f"**{b['table_id']}** · {b['booking_id']}")
                        st.caption(f"{b['zone']} • {b['people']} คน • จองเมื่อ {b['reserved_at']}")
                    with c2:
                        st.markdown(status_text)

st.divider()
st.caption("School Table Booking System • ตัวอย่างระบบสำหรับโครงงาน สามารถปรับจำนวนโต๊ะและชื่อโซนได้ในไฟล์ app.py")
