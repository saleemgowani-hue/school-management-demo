"""
================================================================================
 SCHOOL MANAGEMENT SOFTWARE  --  app.py (Streamlit UI Layer)
 EduManage Pro
================================================================================
 Run with:

     streamlit run app.py

 On first run, database.py automatically creates school.db with all
 required tables, a default Super Admin account and the 25 license keys
 (also written out to license_keys.txt for your records).

 Default login (change the password immediately after first login):
     Username : admin
     Password : admin123

 This file only contains presentation logic (pages, forms, charts, styling).
 All data access and business rules (auth, license/trial, ID generation)
 live in database.py.
================================================================================
"""

import io
import sqlite3
from datetime import date, datetime, timedelta

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from database import (
    APP_NAME, DB_PATH, ROLES, ROLE_PERMISSIONS, GRADE_TABLE, SIGNUP_ROLES,
    TRIAL_DAYS, LICENSE_VALIDITY_DAYS, TOTAL_LICENSE_KEYS,
    run, fetch_all, fetch_one, df, init_db,
    hash_pw, authenticate, has_access, signup_user, set_user_active, change_password,
    get_license_status, activate_license,
    next_admission_no, next_student_id, next_employee_code,
    next_receipt_no, next_book_code,
)


# ==============================================================================
# STYLING
# ==============================================================================

LIGHT_BLUE_SIDEBAR_CSS = """
<style>
section[data-testid="stSidebar"] { background: #dff1ff !important; }
section[data-testid="stSidebar"] > div { background: #dff1ff !important; }
</style>
"""

def inject_css():
    theme = st.session_state.get("theme", "Light")
    if theme == "Dark":
        bg = "#0f1420"
        panel = "#171d2e"
        text = "#eef1f8"
        subtext = "#a3acc2"
        border = "#2a3350"
        card_grad_extra = "0.85"
    else:
        bg = "#f4f6fb"
        panel = "#ffffff"
        text = "#1c2333"
        subtext = "#5b6479"
        border = "#e6e9f2"
        card_grad_extra = "1"

    st.markdown(f"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] {{
        font-family: 'Poppins', sans-serif;
    }}

    .stApp {{
        background: {bg};
        color: {text};
    }}

    section[data-testid="stSidebar"] {{
        background: #dff1ff !important;
        min-width: 360px !important;
        max-width: 360px !important;
    }}
    section[data-testid="stSidebar"] > div {{
        background: #dff1ff !important;
    }}
    section[data-testid="stSidebar"] * {{
        color: #000000 !important;
    }}
    /* Multicolour left navigation buttons */
    section[data-testid="stSidebar"] div[data-testid="stRadio"] > div[role="radiogroup"] {{
        gap: 8px !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label {{
        display: flex !important;
        align-items: center !important;
        width: 100% !important;
        min-height: 58px !important;
        box-sizing: border-box !important;
        padding: 12px 16px !important;
        margin: 0 !important;
        border-radius: 13px !important;
        border: 1px solid rgba(0,0,0,0.08) !important;
        font-size: 20px !important;
        font-weight: 800 !important;
        background: linear-gradient(135deg,#34406f,#454f82) !important;
        box-shadow: 0 3px 9px rgba(0,0,0,0.12) !important;
        cursor: pointer !important;
        transition: all 0.16s ease !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label > div:last-child {{
        color: #ffffff !important;
        font-family: 'Poppins', sans-serif !important;
        font-size: 20px !important;
        font-weight: 700 !important;
        line-height: 1.2 !important;
        letter-spacing: 0.25px !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.28) !important;
    }}
    section[data-testid="stSidebar"] .stRadio label p {{
        color: #ffffff !important;
        font-family: 'Poppins', sans-serif !important;
        font-size: 20px !important;
        font-weight: 700 !important;
        letter-spacing: 0.25px !important;
        text-shadow: 0 1px 2px rgba(0,0,0,0.28) !important;
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3,
    section[data-testid="stSidebar"] p,
    section[data-testid="stSidebar"] span,
    section[data-testid="stSidebar"] div {{
        color: #000000 !important;
    }}

    /* Attractive white typography for navigation buttons */
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label,
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label span,
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label div {{
        font-family: 'Poppins', sans-serif !important;
    }}
    
section[data-testid="stSidebar"] div[data-testid="stRadio"] label:hover {{
        transform: translateX(3px) !important;
        filter: brightness(1.10) !important;
        box-shadow: 0 5px 13px rgba(0,0,0,0.20) !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:has(input:checked) {{
        outline: 2px solid rgba(255,255,255,0.72) !important;
        transform: translateX(4px) !important;
        box-shadow: 0 6px 15px rgba(0,0,0,0.25) !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label > div:first-child {{
        display: none !important;
    }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(1) {{ background: linear-gradient(135deg,#2563eb,#3b82f6) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(2) {{ background: linear-gradient(135deg,#059669,#10b981) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(3) {{ background: linear-gradient(135deg,#7c3aed,#8b5cf6) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(4) {{ background: linear-gradient(135deg,#ea580c,#f97316) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(5) {{ background: linear-gradient(135deg,#0891b2,#06b6d4) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(6) {{ background: linear-gradient(135deg,#dc2626,#ef4444) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(7) {{ background: linear-gradient(135deg,#db2777,#ec4899) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(8) {{ background: linear-gradient(135deg,#92400e,#d97706) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(9) {{ background: linear-gradient(135deg,#1d4ed8,#2563eb) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(10) {{ background: linear-gradient(135deg,#0f766e,#14b8a6) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(11) {{ background: linear-gradient(135deg,#be123c,#f43f5e) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(12) {{ background: linear-gradient(135deg,#4338ca,#6366f1) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(13) {{ background: linear-gradient(135deg,#15803d,#22c55e) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(14) {{ background: linear-gradient(135deg,#0369a1,#0ea5e9) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(15) {{ background: linear-gradient(135deg,#9333ea,#c084fc) !important; }}
    section[data-testid="stSidebar"] div[data-testid="stRadio"] label:nth-child(16) {{ background: linear-gradient(135deg,#475569,#64748b) !important; }}

    div[data-testid="stMetric"] {{
        background: {panel};
        border: 1px solid {border};
        border-radius: 14px;
        padding: 14px 16px;
        box-shadow: 0 2px 10px rgba(20,25,50,0.06);
    }}

    .kpi-card {{
        border-radius: 16px;
        padding: 18px 20px;
        color: white;
        box-shadow: 0 6px 18px rgba(20,25,60,0.18);
        transition: transform 0.15s ease;
        opacity: {card_grad_extra};
        min-height: 108px;
    }}
    .kpi-card:hover {{ transform: translateY(-3px); }}
    .kpi-title {{ font-size: 13px; opacity: 0.9; font-weight: 500; }}
    .kpi-value {{ font-size: 28px; font-weight: 800; margin-top: 6px; }}

    .grad-1 {{ background: linear-gradient(135deg,#6a5cf5,#8f7bff); }}
    .grad-2 {{ background: linear-gradient(135deg,#17b88f,#3fd6ac); }}
    .grad-3 {{ background: linear-gradient(135deg,#ff8a3d,#ffb057); }}
    .grad-4 {{ background: linear-gradient(135deg,#ff5f8f,#ff8ab0); }}
    .grad-5 {{ background: linear-gradient(135deg,#2f8fff,#5fb2ff); }}
    .grad-6 {{ background: linear-gradient(135deg,#ff4d6d,#ff7a92); }}
    .grad-7 {{ background: linear-gradient(135deg,#22c1c3,#5cdbdd); }}
    .grad-8 {{ background: linear-gradient(135deg,#7b61ff,#b18bff); }}
    .grad-9 {{ background: linear-gradient(135deg,#f7b733,#fc4a1a); }}
    .grad-10 {{ background: linear-gradient(135deg,#43cea2,#185a9d); }}

    .stButton>button {{
        background: linear-gradient(135deg,#6a5cf5,#8f7bff);
        color: white;
        border: none;
        border-radius: 10px;
        padding: 0.5em 1.2em;
        font-weight: 600;
        transition: all 0.15s ease;
        box-shadow: 0 3px 10px rgba(106,92,245,0.25);
    }}
    .stButton>button:hover {{
        transform: translateY(-2px);
        box-shadow: 0 6px 16px rgba(106,92,245,0.35);
    }}

    div[data-testid="stForm"] {{
        background: {panel};
        border: 1px solid {border};
        border-radius: 16px;
        padding: 20px;
    }}

    .app-header {{
        padding: 14px 20px;
        border-radius: 16px;
        background: linear-gradient(120deg,#1a1f3c,#3b3f8f);
        color: white;
        margin-bottom: 18px;
    }}
    .app-header h2 {{ margin: 0; }}
    .dashboard-title {{
        font-size: 44px !important;
        line-height: 1.08 !important;
        font-weight: 900 !important;
        color: #000000 !important;
        margin: 4px 0 6px 0 !important;
        letter-spacing: -0.8px;
    }}
    .dashboard-subtitle {{
        font-size: 18px !important;
        font-weight: 700 !important;
        color: #111111 !important;
        margin-bottom: 18px !important;
    }}
    .app-header span {{ opacity: 0.85; font-size: 13px; }}

    .section-card {{
        background: {panel};
        border: 1px solid {border};
        border-radius: 16px;
        padding: 18px;
        margin-bottom: 14px;
    }}

    .badge {{
        display: inline-block;
        padding: 3px 10px;
        border-radius: 999px;
        font-size: 12px;
        font-weight: 600;
    }}
    .badge-green {{ background:#dcf7ec; color:#0f9d64; }}
    .badge-red {{ background:#fde3e8; color:#e14361; }}
    .badge-orange {{ background:#fff1de; color:#e18b1f; }}

    ::-webkit-scrollbar {{ width: 8px; height: 8px; }}
    ::-webkit-scrollbar-thumb {{ background: #b7bee0; border-radius: 8px; }}

    footer {{visibility: hidden;}}
    #MainMenu {{visibility: hidden;}}
    </style>
    """, unsafe_allow_html=True)


def kpi_card(col, title, value, grad_class):
    col.markdown(f"""
    <div class="kpi-card {grad_class}">
        <div class="kpi-title">{title}</div>
        <div class="kpi-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def image_to_b64(uploaded_file):
    if uploaded_file is None:
        return None
    return base64.b64encode(uploaded_file.getvalue()).decode("utf-8")


def b64_to_bytes(b64str):
    if not b64str:
        return None
    return base64.b64decode(b64str)


def to_excel_bytes(dataframe: pd.DataFrame, sheet_name="Report"):
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine="openpyxl") as writer:
        dataframe.to_excel(writer, index=False, sheet_name=sheet_name)
        ws = writer.sheets[sheet_name]
        for i, col in enumerate(dataframe.columns, start=1):
            max_len = max([len(str(col))] + [len(str(v)) for v in dataframe[col].astype(str)])
            ws.column_dimensions[chr(64 + i) if i <= 26 else "A"].width = min(max_len + 3, 45)
    return output.getvalue()


def grade_for(pct):
    for low, high, g in GRADE_TABLE:
        if low <= pct <= high:
            return g
    return "N/A"


def alert(msg, kind="success"):
    if kind == "success":
        st.success(msg)
    elif kind == "error":
        st.error(msg)
    else:
        st.warning(msg)


# ==============================================================================
# APP HEADER
# ==============================================================================

def page_header(title, subtitle=""):
    st.markdown(f"""
    <div class="app-header">
        <h2>{title}</h2>
        <span>{subtitle}</span>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# LOGIN / ACTIVATION SCREENS
# ==============================================================================

def screen_login():
    inject_css()
    settings = fetch_one("SELECT * FROM settings WHERE id = 1")
    st.markdown(f"""
    <div style="text-align:center; margin-top:40px;">
        <h1 style="font-weight:800;">🏫 {APP_NAME}</h1>
        <p style="color:#5b6479;">{settings['school_name']} &mdash; School Management Software</p>
    </div>
    """, unsafe_allow_html=True)

    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        tab_signin, tab_signup = st.tabs(["🔐 Sign In", "🆕 Sign Up"])

        with tab_signin:
            with st.form("login_form"):
                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                submitted = st.form_submit_button("Login", use_container_width=True)
                if submitted:
                    if not username or not password:
                        alert("Please enter both username and password.", "error")
                    else:
                        user = authenticate(username, password)
                        if user:
                            st.session_state.user = user
                            st.session_state.theme = settings.get("theme", "Light")
                            st.rerun()
                        else:
                            alert("Invalid username or password, or this account is inactive.", "error")

        with tab_signup:
            st.caption("Create a staff account. New accounts can be reviewed and deactivated any time by a Super Admin under Settings > User Accounts.")
            with st.form("signup_form", clear_on_submit=True):
                full_name = st.text_input("Full Name *")
                col1, col2 = st.columns(2)
                new_username = col1.text_input("Choose a Username *")
                role = col2.selectbox("Role *", SIGNUP_ROLES)
                email = st.text_input("Email")
                col3, col4 = st.columns(2)
                new_password = col3.text_input("Password *", type="password")
                confirm_password = col4.text_input("Confirm Password *", type="password")
                submitted_signup = st.form_submit_button("Create Account", use_container_width=True)
                if submitted_signup:
                    if new_password != confirm_password:
                        alert("Passwords do not match.", "error")
                    else:
                        ok, msg = signup_user(new_username, new_password, full_name, role, email)
                        alert(msg, "success" if ok else "error")


def screen_activation(license_info):
    inject_css()
    st.markdown(f"""
    <div style="text-align:center; margin-top:40px;">
        <h1>🔒 Activation Required</h1>
        <p style="color:#5b6479;">Your 14-day free trial has ended. Please activate {APP_NAME} to continue.</p>
    </div>
    """, unsafe_allow_html=True)

    _, mid, _ = st.columns([1, 1.1, 1])
    with mid:
        with st.form("activation_form"):
            st.markdown("#### 🗝️ Enter License Key")
            key_input = st.text_input("License Key", placeholder="EDU-XXXX-XXXX-XXXX-XXXX")
            submitted = st.form_submit_button("Activate Now", use_container_width=True)
            if submitted:
                if not key_input:
                    alert("Please enter a license key.", "error")
                else:
                    ok, msg = activate_license(key_input)
                    if ok:
                        alert(msg, "success")
                        st.rerun()
                    else:
                        alert(msg, "error")

        if "user" in st.session_state and st.session_state.user["role"] == "Super Admin":
            if st.button("Logout", use_container_width=True):
                del st.session_state.user
                st.rerun()


# ==============================================================================
# DASHBOARD
# ==============================================================================

def page_dashboard():
    st.markdown("<div class='dashboard-title'>SN School management System</div>", unsafe_allow_html=True)
    st.markdown(f"<div class='dashboard-subtitle'>📊 Dashboard &nbsp;•&nbsp; Welcome back, {st.session_state.user['full_name']} ({st.session_state.user['role']})</div>", unsafe_allow_html=True)

    total_students = fetch_one("SELECT COUNT(*) c FROM students WHERE status='Active'")["c"]
    total_teachers = fetch_one("SELECT COUNT(*) c FROM teachers WHERE status='Active'")["c"]
    total_staff = fetch_one("SELECT COUNT(*) c FROM staff WHERE status='Active'")["c"]
    today = date.today().isoformat()
    today_attendance = fetch_one(
        "SELECT COUNT(*) c FROM student_attendance WHERE att_date = ? AND status='Present'", (today,)
    )["c"]
    fees_today = fetch_one(
        "SELECT COALESCE(SUM(amount_paid),0) s FROM fee_payments WHERE payment_date = ?", (today,)
    )["s"]
    total_due = fetch_one("SELECT COALESCE(SUM(amount),0) s FROM fee_structure")["s"] or 0
    total_paid = fetch_one("SELECT COALESCE(SUM(amount_paid),0) s FROM fee_payments")["s"] or 0
    pending_fees = max(total_due - total_paid, 0)
    library_books = fetch_one("SELECT COALESCE(SUM(total_copies),0) c FROM library_books")["c"]
    issued_books = fetch_one("SELECT COUNT(*) c FROM book_issues WHERE status='Issued'")["c"]
    new_admissions = fetch_one(
        "SELECT COUNT(*) c FROM students WHERE admission_date >= date('now','-30 day')"
    )["c"]

    row1 = st.columns(5)
    kpi_card(row1[0], "Total Students", total_students, "grad-1")
    kpi_card(row1[1], "Total Teachers", total_teachers, "grad-2")
    kpi_card(row1[2], "Total Staff", total_staff, "grad-3")
    kpi_card(row1[3], "Today's Attendance", today_attendance, "grad-4")
    kpi_card(row1[4], "New Admissions (30d)", new_admissions, "grad-5")

    st.write("")
    row2 = st.columns(5)
    kpi_card(row2[0], "Fees Collected Today", f"₹{fees_today:,.0f}", "grad-6")
    kpi_card(row2[1], "Pending Fees", f"₹{pending_fees:,.0f}", "grad-7")
    kpi_card(row2[2], "Library Books", library_books, "grad-8")
    kpi_card(row2[3], "Issued Books", issued_books, "grad-9")

    bdays = fetch_all(
        "SELECT full_name, dob FROM students WHERE strftime('%m-%d', dob) = strftime('%m-%d','now') AND status='Active'"
    )
    kpi_card(row2[4], "Today's Birthdays", len(bdays), "grad-10")

    st.write("")
    st.markdown("#### ⚡ Quick Actions")
    qcols = st.columns(6)
    quick = [
        ("🧾 Admission", "Students"), ("📅 Attendance", "Attendance"),
        ("💰 Fee Collection", "Fees"), ("📝 Examination", "Exams"),
        ("📈 Reports", "Reports"), ("⚙️ Settings", "Settings"),
    ]
    for c, (label, target) in zip(qcols, quick):
        if c.button(label, use_container_width=True):
            st.session_state.nav_override = target
            st.rerun()

    st.write("")
    left, right = st.columns([1.3, 1])
    with left:
        st.markdown("##### 📈 Attendance Trend (Last 14 days)")
        att_df = df("""
            SELECT att_date, SUM(CASE WHEN status='Present' THEN 1 ELSE 0 END) as present,
                   SUM(CASE WHEN status='Absent' THEN 1 ELSE 0 END) as absent
            FROM student_attendance
            WHERE att_date >= date('now','-14 day')
            GROUP BY att_date ORDER BY att_date
        """)
        if not att_df.empty:
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=att_df["att_date"], y=att_df["present"], mode="lines+markers",
                                      name="Present", line=dict(color="#17b88f", width=3)))
            fig.add_trace(go.Scatter(x=att_df["att_date"], y=att_df["absent"], mode="lines+markers",
                                      name="Absent", line=dict(color="#ff5f8f", width=3)))
            fig.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10),
                               plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
                               legend=dict(orientation="h", y=1.1))
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No attendance data recorded yet.")

    with right:
        st.markdown("##### 🎓 Students by Class")
        class_df = df("""
            SELECT c.class_name || '-' || c.section as class_label, COUNT(s.id) as cnt
            FROM classes c LEFT JOIN students s ON s.class_id = c.id AND s.status='Active'
            GROUP BY c.id
        """)
        if not class_df.empty:
            fig2 = px.pie(class_df, names="class_label", values="cnt", hole=0.5,
                           color_discrete_sequence=px.colors.sequential.Purples_r)
            fig2.update_layout(height=320, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No classes created yet.")

    st.write("")
    col_a, col_b = st.columns(2)
    with col_a:
        st.markdown("##### 🎂 Today's Birthdays")
        if bdays:
            for b in bdays:
                st.markdown(f"🎉 **{b['full_name']}**")
        else:
            st.caption("No birthdays today.")
    with col_b:
        st.markdown("##### 🔔 Recent Notices")
        notices = fetch_all("SELECT * FROM notices ORDER BY notice_date DESC LIMIT 5")
        if notices:
            for n in notices:
                st.markdown(f"**{n['title']}** &nbsp; `{n['notice_date']}`  \n{n['description'] or ''}")
        else:
            st.caption("No notices posted yet.")


# ==============================================================================
# STUDENT MANAGEMENT
# ==============================================================================

def class_options():
    rows = fetch_all("SELECT id, class_name, section FROM classes ORDER BY class_name, section")
    return {f"{r['class_name']} - {r['section']}": r["id"] for r in rows}


def route_options():
    rows = fetch_all("SELECT id, route_name FROM transport_routes")
    return {r["route_name"]: r["id"] for r in rows}


def page_students():
    page_header("🎓 Student Management", "Admission, profiles, search, promotion and more")
    tabs = st.tabs(["➕ Admission", "🔍 Search / Profile", "✏️ Update", "⬆️ Promotion / Transfer"])

    # ---- Admission ----
    with tabs[0]:
        c_opts = class_options()
        if not c_opts:
            st.warning("Please create at least one Class & Section first (Classes module).")
        with st.form("admission_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            full_name = col1.text_input("Full Name *")
            dob = col2.date_input("Date of Birth", value=date(2015, 1, 1), min_value=date(1990, 1, 1), max_value=date.today())
            gender = col3.selectbox("Gender", ["Male", "Female", "Other"])

            col4, col5, col6 = st.columns(3)
            blood_group = col4.selectbox("Blood Group", ["A+", "A-", "B+", "B-", "O+", "O-", "AB+", "AB-", "Unknown"])
            category = col5.selectbox("Category", ["General", "OBC", "SC", "ST", "Other"])
            class_label = col6.selectbox("Class - Section *", list(c_opts.keys()) if c_opts else ["-"])

            col7, col8 = st.columns(2)
            roll_no = col7.text_input("Roll No")
            father_name = col8.text_input("Father's Name")

            col9, col10 = st.columns(2)
            mother_name = col9.text_input("Mother's Name")
            guardian_phone = col10.text_input("Guardian Phone *")

            col11, col12 = st.columns(2)
            guardian_email = col11.text_input("Guardian Email")
            emergency_contact = col12.text_input("Emergency Contact")

            address = st.text_area("Address")

            col13, col14, col15 = st.columns(3)
            transport_required = col13.checkbox("Needs Transport")
            r_opts = route_options()
            route_choice = col13.selectbox("Route", ["None"] + list(r_opts.keys())) if transport_required else "None"
            hostel_required = col14.checkbox("Needs Hostel")
            photo = col15.file_uploader("Student Photo", type=["png", "jpg", "jpeg"])

            documents_note = st.text_input("Documents Submitted (e.g. Birth Cert, Aadhaar)")

            submitted = st.form_submit_button("Admit Student", use_container_width=True)
            if submitted:
                if not full_name or not guardian_phone or not c_opts:
                    alert("Full Name, Guardian Phone and a Class are required.", "error")
                else:
                    adm_no = next_admission_no()
                    stu_id = next_student_id()
                    photo_b64 = image_to_b64(photo)
                    route_id = r_opts.get(route_choice) if transport_required and route_choice != "None" else None
                    run("""INSERT INTO students
                        (admission_no, student_id, full_name, dob, gender, blood_group, category,
                         class_id, roll_no, father_name, mother_name, guardian_phone, guardian_email,
                         address, emergency_contact, transport_required, route_id, hostel_required,
                         photo_blob, documents_note)
                        VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
                        (adm_no, stu_id, full_name, dob.isoformat(), gender, blood_group, category,
                         c_opts[class_label], roll_no, father_name, mother_name, guardian_phone,
                         guardian_email, address, emergency_contact, int(transport_required),
                         route_id, int(hostel_required), photo_b64, documents_note))
                    alert(f"Student admitted successfully! Admission No: {adm_no} · Student ID: {stu_id}", "success")

    # ---- Search / Profile ----
    with tabs[1]:
        search_q = st.text_input("🔍 Search by name, admission no, student ID or phone")
        query = """SELECT s.*, c.class_name, c.section FROM students s
                   LEFT JOIN classes c ON c.id = s.class_id WHERE 1=1"""
        params = []
        if search_q:
            query += """ AND (s.full_name LIKE ? OR s.admission_no LIKE ? OR s.student_id LIKE ? OR s.guardian_phone LIKE ?)"""
            like = f"%{search_q}%"
            params += [like, like, like, like]
        query += " ORDER BY s.id DESC"
        results = fetch_all(query, tuple(params))

        st.caption(f"{len(results)} student(s) found")
        for r in results[:50]:
            with st.expander(f"{r['full_name']}  ·  {r['admission_no']}  ·  Class {r['class_name'] or '-'}-{r['section'] or ''}"):
                cimg, cinfo = st.columns([1, 3])
                with cimg:
                    photo_bytes = b64_to_bytes(r["photo_blob"])
                    if photo_bytes:
                        st.image(photo_bytes, width=120)
                    else:
                        st.markdown("🧑‍🎓")
                    status_badge = "badge-green" if r["status"] == "Active" else "badge-red"
                    st.markdown(f"<span class='badge {status_badge}'>{r['status']}</span>", unsafe_allow_html=True)
                with cinfo:
                    st.markdown(f"""
                    **Student ID:** {r['student_id']}  ·  **Roll No:** {r['roll_no'] or '-'}  
                    **DOB:** {r['dob'] or '-'}  ·  **Gender:** {r['gender'] or '-'}  ·  **Blood Group:** {r['blood_group'] or '-'}  
                    **Father:** {r['father_name'] or '-'}  ·  **Mother:** {r['mother_name'] or '-'}  
                    **Guardian Phone:** {r['guardian_phone'] or '-'}  ·  **Email:** {r['guardian_email'] or '-'}  
                    **Address:** {r['address'] or '-'}  
                    **Emergency Contact:** {r['emergency_contact'] or '-'}  
                    **Category:** {r['category'] or '-'}  ·  **Transport:** {'Yes' if r['transport_required'] else 'No'}  ·  **Hostel:** {'Yes' if r['hostel_required'] else 'No'}
                    """)

    # ---- Update ----
    with tabs[2]:
        all_students = fetch_all("SELECT id, full_name, admission_no FROM students ORDER BY full_name")
        options = {f"{s['full_name']} ({s['admission_no']})": s["id"] for s in all_students}
        if options:
            choice = st.selectbox("Select Student to Update", list(options.keys()))
            sid = options[choice]
            rec = fetch_one("SELECT * FROM students WHERE id = ?", (sid,))
            c_opts = class_options()
            inv_class = {v: k for k, v in c_opts.items()}
            with st.form("update_student_form"):
                col1, col2, col3 = st.columns(3)
                full_name = col1.text_input("Full Name", value=rec["full_name"])
                guardian_phone = col2.text_input("Guardian Phone", value=rec["guardian_phone"] or "")
                status = col3.selectbox("Status", ["Active", "Inactive", "Transferred", "Left"],
                                         index=["Active", "Inactive", "Transferred", "Left"].index(rec["status"]) if rec["status"] in ["Active", "Inactive", "Transferred", "Left"] else 0)
                col4, col5 = st.columns(2)
                current_class_label = inv_class.get(rec["class_id"], list(c_opts.keys())[0] if c_opts else "-")
                class_label = col4.selectbox("Class - Section", list(c_opts.keys()) if c_opts else ["-"],
                                              index=list(c_opts.keys()).index(current_class_label) if current_class_label in c_opts else 0)
                roll_no = col5.text_input("Roll No", value=rec["roll_no"] or "")
                address = st.text_area("Address", value=rec["address"] or "")
                submitted = st.form_submit_button("Save Changes", use_container_width=True)
                if submitted:
                    run("""UPDATE students SET full_name=?, guardian_phone=?, status=?, class_id=?, roll_no=?, address=?
                           WHERE id = ?""",
                        (full_name, guardian_phone, status, c_opts.get(class_label), roll_no, address, sid))
                    alert("Student record updated successfully.", "success")
        else:
            st.info("No students found. Please add a student first.")

    # ---- Promotion / Transfer ----
    with tabs[3]:
        st.markdown("##### ⬆️ Class Promotion")
        c_opts = class_options()
        if len(c_opts) < 1:
            st.info("Create classes first to enable promotion.")
        else:
            col1, col2 = st.columns(2)
            from_class = col1.selectbox("From Class - Section", list(c_opts.keys()), key="promo_from")
            to_class = col2.selectbox("To Class - Section", list(c_opts.keys()), key="promo_to")
            students_in_class = fetch_all(
                "SELECT id, full_name, admission_no FROM students WHERE class_id = ? AND status='Active'",
                (c_opts[from_class],)
            )
            if students_in_class:
                sel = st.multiselect(
                    "Select students to promote",
                    [f"{s['full_name']} ({s['admission_no']})" for s in students_in_class],
                )
                if st.button("Promote Selected Students", use_container_width=True):
                    id_map = {f"{s['full_name']} ({s['admission_no']})": s["id"] for s in students_in_class}
                    for label in sel:
                        run("UPDATE students SET class_id = ? WHERE id = ?", (c_opts[to_class], id_map[label]))
                    alert(f"{len(sel)} student(s) promoted to {to_class}.", "success")
            else:
                st.caption("No active students in the selected class.")

        st.divider()
        st.markdown("##### 📄 Issue Transfer Certificate")
        all_students = fetch_all("SELECT id, full_name, admission_no FROM students WHERE status='Active' ORDER BY full_name")
        options = {f"{s['full_name']} ({s['admission_no']})": s["id"] for s in all_students}
        if options:
            choice = st.selectbox("Select Student", list(options.keys()), key="tc_select")
            reason = st.text_input("Reason for Transfer")
            if st.button("Generate Transfer Certificate", use_container_width=True):
                sid = options[choice]
                run("UPDATE students SET status = 'Transferred' WHERE id = ?", (sid,))
                run("INSERT INTO certificates_log (student_id, cert_type) VALUES (?, 'Transfer Certificate')", (sid,))
                rec = fetch_one("SELECT * FROM students WHERE id = ?", (sid,))
                settings = fetch_one("SELECT * FROM settings WHERE id = 1")
                cert_html = build_certificate_html(rec, settings, "Transfer Certificate", reason)
                st.success("Transfer Certificate generated.")
                st.download_button("⬇️ Download Certificate (HTML)", cert_html,
                                    file_name=f"TC_{rec['admission_no']}.html", mime="text/html")


def build_certificate_html(student, settings, cert_type, extra_note=""):
    html = f"""
    <html><head><meta charset="utf-8"><style>
    body {{ font-family: 'Georgia', serif; padding: 50px; }}
    .box {{ border: 6px double #2b3166; padding: 40px; text-align:center; }}
    h1 {{ color:#2b3166; }}
    .sign {{ margin-top:60px; display:flex; justify-content:space-between; }}
    </style></head><body>
    <div class="box">
        <h1>{settings['school_name']}</h1>
        <p>{settings['address'] or ''} &nbsp; | &nbsp; {settings['phone'] or ''} &nbsp; | &nbsp; {settings['email'] or ''}</p>
        <h2>{cert_type.upper()}</h2>
        <p>This is to certify that <b>{student['full_name']}</b>, Admission No. <b>{student['admission_no']}</b>,
        was a bonafide student of this institution.</p>
        <p>Date of Birth: <b>{student['dob'] or '-'}</b></p>
        <p>{extra_note}</p>
        <p>Issued on: {date.today().strftime('%d %B %Y')}</p>
        <div class="sign">
            <span>_________________________<br>Class Teacher</span>
            <span>_________________________<br>Principal</span>
        </div>
    </div>
    </body></html>
    """
    return html


# ==============================================================================
# CLASS MANAGEMENT
# ==============================================================================

def page_classes():
    page_header("🏷️ Class Management", "Classes, sections and academic sessions")
    col1, col2 = st.columns([1, 1.3])

    with col1:
        st.markdown("##### ➕ Create Class / Section")
        teachers = fetch_all("SELECT id, full_name FROM teachers WHERE status='Active'")
        t_opts = {t["full_name"]: t["id"] for t in teachers}
        with st.form("class_form", clear_on_submit=True):
            class_name = st.text_input("Class Name * (e.g. Grade 5, Class X)")
            section = st.text_input("Section * (e.g. A, B)")
            session = st.text_input("Academic Session *", value="2025-2026")
            teacher_choice = st.selectbox("Class Teacher", ["None"] + list(t_opts.keys()))
            submitted = st.form_submit_button("Create Class", use_container_width=True)
            if submitted:
                if not class_name or not section or not session:
                    alert("Class Name, Section and Session are required.", "error")
                else:
                    try:
                        run("INSERT INTO classes (class_name, section, academic_session, class_teacher_id) VALUES (?,?,?,?)",
                            (class_name.strip(), section.strip(), session.strip(),
                             t_opts.get(teacher_choice) if teacher_choice != "None" else None))
                        alert("Class created successfully.", "success")
                    except sqlite3.IntegrityError:
                        alert("This Class-Section-Session already exists.", "error")

    with col2:
        st.markdown("##### 📋 Existing Classes")
        classes_df = df("""
            SELECT c.id, c.class_name as Class, c.section as Section, c.academic_session as Session,
                   COALESCE(t.full_name,'-') as 'Class Teacher',
                   (SELECT COUNT(*) FROM students s WHERE s.class_id=c.id AND s.status='Active') as Students
            FROM classes c LEFT JOIN teachers t ON t.id = c.class_teacher_id
            ORDER BY c.class_name, c.section
        """)
        st.dataframe(classes_df.drop(columns=["id"]) if not classes_df.empty else classes_df, use_container_width=True, hide_index=True)

        if not classes_df.empty:
            del_choice = st.selectbox(
                "Delete a class", ["-"] + [f"{r.Class}-{r.Section} ({r.Session})" for r in classes_df.itertuples()]
            )
            if del_choice != "-" and st.button("🗑️ Delete Selected Class"):
                idx = [f"{r.Class}-{r.Section} ({r.Session})" for r in classes_df.itertuples()].index(del_choice)
                class_id = int(classes_df.iloc[idx]["id"])
                in_use = fetch_one("SELECT COUNT(*) c FROM students WHERE class_id=?", (class_id,))["c"]
                if in_use > 0:
                    alert("Cannot delete: students are assigned to this class.", "error")
                else:
                    run("DELETE FROM classes WHERE id = ?", (class_id,))
                    alert("Class deleted.", "success")
                    st.rerun()


# ==============================================================================
# ATTENDANCE
# ==============================================================================

def page_attendance():
    page_header("📅 Attendance", "Daily, class-wise, teacher and staff attendance")
    tabs = st.tabs(["🧑‍🎓 Student Attendance", "📊 Monthly Report", "🧑‍🏫 Teacher / Staff Attendance"])

    with tabs[0]:
        c_opts = class_options()
        if not c_opts:
            st.info("Create a class first.")
        else:
            col1, col2 = st.columns([1, 1])
            class_label = col1.selectbox("Class - Section", list(c_opts.keys()))
            att_date = col2.date_input("Attendance Date", value=date.today())
            students = fetch_all(
                "SELECT id, full_name, roll_no FROM students WHERE class_id=? AND status='Active' ORDER BY roll_no, full_name",
                (c_opts[class_label],)
            )
            if students:
                existing = {
                    r["student_id"]: r["status"] for r in fetch_all(
                        "SELECT student_id, status FROM student_attendance WHERE att_date=? AND student_id IN ({})".format(
                            ",".join(str(s["id"]) for s in students)
                        ),
                        (att_date.isoformat(),)
                    )
                }
                with st.form("attendance_form"):
                    statuses = {}
                    for s in students:
                        default = existing.get(s["id"], "Present")
                        statuses[s["id"]] = st.radio(
                            f"{s['full_name']} (Roll {s['roll_no'] or '-'})",
                            ["Present", "Absent", "Leave"],
                            index=["Present", "Absent", "Leave"].index(default) if default in ["Present", "Absent", "Leave"] else 0,
                            horizontal=True, key=f"att_{s['id']}"
                        )
                    submitted = st.form_submit_button("Save Attendance", use_container_width=True)
                    if submitted:
                        for sid, status in statuses.items():
                            run("""INSERT INTO student_attendance (student_id, att_date, status)
                                   VALUES (?,?,?)
                                   ON CONFLICT(student_id, att_date) DO UPDATE SET status=excluded.status""",
                                (sid, att_date.isoformat(), status))
                        alert("Attendance saved successfully.", "success")
            else:
                st.info("No active students in this class.")

    with tabs[1]:
        c_opts = class_options()
        col1, col2 = st.columns(2)
        class_label = col1.selectbox("Class - Section", ["All"] + list(c_opts.keys()), key="report_class")
        month = col2.text_input("Month (YYYY-MM)", value=date.today().strftime("%Y-%m"))
        query = """SELECT s.full_name as Student, sa.att_date as Date, sa.status as Status
                   FROM student_attendance sa JOIN students s ON s.id = sa.student_id
                   WHERE sa.att_date LIKE ?"""
        params = [f"{month}%"]
        if class_label != "All" and c_opts:
            query += " AND s.class_id = ?"
            params.append(c_opts[class_label])
        query += " ORDER BY sa.att_date, s.full_name"
        report_df = df(query, tuple(params))
        st.dataframe(report_df, use_container_width=True, hide_index=True)
        if not report_df.empty:
            summary = report_df.groupby(["Student", "Status"]).size().unstack(fill_value=0).reset_index()
            st.markdown("###### Summary")
            st.dataframe(summary, use_container_width=True, hide_index=True)
            st.download_button("⬇️ Export to Excel", to_excel_bytes(report_df, "Attendance"),
                                file_name=f"attendance_{month}.xlsx")

    with tabs[2]:
        person_type = st.radio("Type", ["Teacher", "Staff"], horizontal=True)
        table = "teachers" if person_type == "Teacher" else "staff"
        people = fetch_all(f"SELECT id, full_name FROM {table} WHERE status='Active' ORDER BY full_name")
        att_date2 = st.date_input("Date", value=date.today(), key="staff_att_date")
        if people:
            with st.form("staff_attendance_form"):
                statuses = {}
                for p in people:
                    statuses[p["id"]] = st.radio(p["full_name"], ["Present", "Absent", "Leave"],
                                                  horizontal=True, key=f"satt_{person_type}_{p['id']}")
                submitted = st.form_submit_button("Save", use_container_width=True)
                if submitted:
                    for pid, status in statuses.items():
                        run("""INSERT INTO staff_attendance (person_type, person_id, att_date, status)
                               VALUES (?,?,?,?)
                               ON CONFLICT(person_type, person_id, att_date) DO UPDATE SET status=excluded.status""",
                            (person_type, pid, att_date2.isoformat(), status))
                    alert("Attendance saved.", "success")
        else:
            st.info(f"No active {person_type.lower()} records found.")


# ==============================================================================
# FEES MANAGEMENT
# ==============================================================================

def page_fees():
    page_header("💰 Fees Management", "Fee structure, collection, dues and reports")
    tabs = st.tabs(["🏗️ Fee Structure", "🧾 Collect Fee", "📉 Pending / Due List", "📈 Collection Reports"])

    with tabs[0]:
        c_opts = class_options()
        with st.form("fee_structure_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            class_label = col1.selectbox("Class - Section", list(c_opts.keys()) if c_opts else ["-"])
            fee_head = col2.text_input("Fee Head (e.g. Tuition, Transport)")
            amount = col3.number_input("Amount", min_value=0.0, step=100.0)
            session = st.text_input("Academic Session", value="2025-2026")
            submitted = st.form_submit_button("Add Fee Structure", use_container_width=True)
            if submitted:
                if not c_opts or not fee_head or amount <= 0:
                    alert("Please fill all fields correctly.", "error")
                else:
                    run("INSERT INTO fee_structure (class_id, fee_head, amount, academic_session) VALUES (?,?,?,?)",
                        (c_opts[class_label], fee_head, amount, session))
                    alert("Fee structure added.", "success")
        fs_df = df("""SELECT c.class_name||'-'||c.section as Class, f.fee_head as 'Fee Head',
                             f.amount as Amount, f.academic_session as Session
                      FROM fee_structure f JOIN classes c ON c.id=f.class_id ORDER BY c.class_name""")
        st.dataframe(fs_df, use_container_width=True, hide_index=True)

    with tabs[1]:
        all_students = fetch_all("SELECT id, full_name, admission_no FROM students WHERE status='Active' ORDER BY full_name")
        options = {f"{s['full_name']} ({s['admission_no']})": s["id"] for s in all_students}
        if options:
            choice = st.selectbox("Select Student", list(options.keys()))
            sid = options[choice]
            paid_total = fetch_one("SELECT COALESCE(SUM(amount_paid),0) s FROM fee_payments WHERE student_id=?", (sid,))["s"]
            student = fetch_one("SELECT * FROM students WHERE id=?", (sid,))
            due_total = fetch_one("SELECT COALESCE(SUM(amount),0) s FROM fee_structure WHERE class_id=?", (student["class_id"],))["s"] or 0
            st.info(f"Total Due for Class: ₹{due_total:,.0f}  ·  Already Paid: ₹{paid_total:,.0f}  ·  Balance: ₹{max(due_total - paid_total, 0):,.0f}")

            with st.form("fee_collect_form", clear_on_submit=True):
                col1, col2, col3 = st.columns(3)
                fee_head = col1.text_input("Fee Head", value="Tuition Fee")
                amount_paid = col2.number_input("Amount Paid *", min_value=0.0, step=100.0)
                payment_mode = col3.selectbox("Payment Mode", ["Cash", "Card", "UPI", "Bank Transfer", "Cheque"])
                col4, col5 = st.columns(2)
                discount = col4.number_input("Discount", min_value=0.0, step=50.0)
                fine = col5.number_input("Fine", min_value=0.0, step=50.0)
                remarks = st.text_input("Remarks")
                submitted = st.form_submit_button("Collect Fee & Generate Receipt", use_container_width=True)
                if submitted:
                    if amount_paid <= 0:
                        alert("Amount paid must be greater than 0.", "error")
                        st.session_state.pop("last_receipt", None)
                    else:
                        receipt_no = next_receipt_no()
                        run("""INSERT INTO fee_payments
                               (receipt_no, student_id, amount_paid, discount, fine, payment_mode, fee_head, remarks)
                               VALUES (?,?,?,?,?,?,?,?)""",
                            (receipt_no, sid, amount_paid, discount, fine, payment_mode, fee_head, remarks))
                        settings = fetch_one("SELECT * FROM settings WHERE id = 1")
                        receipt_html = build_receipt_html(student, settings, receipt_no, amount_paid, discount, fine, payment_mode, fee_head)
                        # download_button cannot live inside st.form(), so the generated
                        # receipt is stashed in session_state and rendered just below,
                        # outside the form.
                        st.session_state["last_receipt"] = {
                            "receipt_no": receipt_no,
                            "html": receipt_html,
                        }

            last_receipt = st.session_state.get("last_receipt")
            if last_receipt:
                alert(f"Payment collected! Receipt No: {last_receipt['receipt_no']}", "success")
                st.download_button("⬇️ Download Receipt", last_receipt["html"],
                                    file_name=f"{last_receipt['receipt_no']}.html", mime="text/html",
                                    key=f"dl_{last_receipt['receipt_no']}")
        else:
            st.info("No active students found.")

    with tabs[2]:
        due_df = df("""
            SELECT s.full_name as Student, s.admission_no as 'Admission No',
                   c.class_name||'-'||c.section as Class,
                   COALESCE(fs.total_due,0) as 'Total Due',
                   COALESCE(fp.total_paid,0) as 'Total Paid',
                   (COALESCE(fs.total_due,0) - COALESCE(fp.total_paid,0)) as Balance
            FROM students s
            LEFT JOIN classes c ON c.id = s.class_id
            LEFT JOIN (SELECT class_id, SUM(amount) total_due FROM fee_structure GROUP BY class_id) fs ON fs.class_id = s.class_id
            LEFT JOIN (SELECT student_id, SUM(amount_paid) total_paid FROM fee_payments GROUP BY student_id) fp ON fp.student_id = s.id
            WHERE s.status='Active'
            ORDER BY Balance DESC
        """)
        due_df = due_df[due_df["Balance"] > 0]
        st.dataframe(due_df, use_container_width=True, hide_index=True)
        if not due_df.empty:
            st.download_button("⬇️ Export Due List", to_excel_bytes(due_df, "Due List"), file_name="due_list.xlsx")

    with tabs[3]:
        col1, col2 = st.columns(2)
        report_date = col1.date_input("Daily Report Date", value=date.today())
        report_month = col2.text_input("Monthly Report (YYYY-MM)", value=date.today().strftime("%Y-%m"))

        daily_df = df("""SELECT fp.receipt_no as Receipt, s.full_name as Student, fp.fee_head as 'Fee Head',
                                 fp.amount_paid as Amount, fp.payment_mode as Mode, fp.payment_date as Date
                          FROM fee_payments fp JOIN students s ON s.id = fp.student_id
                          WHERE fp.payment_date = ?""", (report_date.isoformat(),))
        st.markdown("###### Daily Collection")
        st.dataframe(daily_df, use_container_width=True, hide_index=True)
        st.metric("Total Collected Today", f"₹{daily_df['Amount'].sum() if not daily_df.empty else 0:,.0f}")
        if not daily_df.empty:
            st.download_button("⬇️ Export Daily Report", to_excel_bytes(daily_df, "Daily Collection"),
                                file_name=f"daily_collection_{report_date}.xlsx")

        monthly_df = df("""SELECT fp.receipt_no as Receipt, s.full_name as Student, fp.fee_head as 'Fee Head',
                                   fp.amount_paid as Amount, fp.payment_mode as Mode, fp.payment_date as Date
                            FROM fee_payments fp JOIN students s ON s.id = fp.student_id
                            WHERE fp.payment_date LIKE ?""", (f"{report_month}%",))
        st.markdown("###### Monthly Collection")
        st.dataframe(monthly_df, use_container_width=True, hide_index=True)
        st.metric("Total Collected This Month", f"₹{monthly_df['Amount'].sum() if not monthly_df.empty else 0:,.0f}")
        if not monthly_df.empty:
            st.download_button("⬇️ Export Monthly Report", to_excel_bytes(monthly_df, "Monthly Collection"),
                                file_name=f"monthly_collection_{report_month}.xlsx")


def build_receipt_html(student, settings, receipt_no, amount, discount, fine, mode, fee_head):
    total = amount - discount + fine
    return f"""
    <html><head><meta charset="utf-8"><style>
    body {{ font-family: Arial, sans-serif; padding: 30px; }}
    .receipt {{ border: 2px solid #333; padding: 25px; max-width: 500px; }}
    table {{ width: 100%; border-collapse: collapse; margin-top: 15px; }}
    td {{ padding: 6px 0; border-bottom: 1px solid #eee; }}
    </style></head><body>
    <div class="receipt">
        <h2>{settings['school_name']}</h2>
        <p>{settings['address'] or ''}</p>
        <h3>Fee Receipt</h3>
        <table>
        <tr><td>Receipt No</td><td>{receipt_no}</td></tr>
        <tr><td>Student Name</td><td>{student['full_name']}</td></tr>
        <tr><td>Admission No</td><td>{student['admission_no']}</td></tr>
        <tr><td>Fee Head</td><td>{fee_head}</td></tr>
        <tr><td>Amount Paid</td><td>₹{amount:,.2f}</td></tr>
        <tr><td>Discount</td><td>₹{discount:,.2f}</td></tr>
        <tr><td>Fine</td><td>₹{fine:,.2f}</td></tr>
        <tr><td><b>Net Total</b></td><td><b>₹{total:,.2f}</b></td></tr>
        <tr><td>Payment Mode</td><td>{mode}</td></tr>
        <tr><td>Date</td><td>{date.today().isoformat()}</td></tr>
        </table>
        <p style="margin-top:30px;">{settings['receipt_footer'] or ''}</p>
    </div>
    </body></html>
    """


# ==============================================================================
# EXAM MANAGEMENT
# ==============================================================================

def page_exams():
    page_header("📝 Exam Management", "Exam types, subjects, marks entry and results")
    tabs = st.tabs(["🗂️ Exam Types", "📚 Subjects", "✍️ Marks Entry", "🏆 Result / Report Card"])

    with tabs[0]:
        with st.form("exam_type_form", clear_on_submit=True):
            col1, col2 = st.columns(2)
            exam_name = col1.text_input("Exam Name (e.g. Mid Term, Final Term)")
            session = col2.text_input("Academic Session", value="2025-2026")
            submitted = st.form_submit_button("Add Exam Type", use_container_width=True)
            if submitted:
                if not exam_name:
                    alert("Exam name is required.", "error")
                else:
                    try:
                        run("INSERT INTO exam_types (exam_name, academic_session) VALUES (?,?)", (exam_name, session))
                        alert("Exam type added.", "success")
                    except sqlite3.IntegrityError:
                        alert("This exam name already exists.", "error")
        st.dataframe(df("SELECT exam_name as 'Exam Name', academic_session as Session FROM exam_types"),
                     use_container_width=True, hide_index=True)

    with tabs[1]:
        c_opts = class_options()
        with st.form("subject_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            class_label = col1.selectbox("Class - Section", list(c_opts.keys()) if c_opts else ["-"])
            subject_name = col2.text_input("Subject Name")
            max_marks = col3.number_input("Max Marks", min_value=1.0, value=100.0)
            submitted = st.form_submit_button("Add Subject", use_container_width=True)
            if submitted:
                if not c_opts or not subject_name:
                    alert("Please fill all fields.", "error")
                else:
                    try:
                        run("INSERT INTO exam_subjects (class_id, subject_name, max_marks) VALUES (?,?,?)",
                            (c_opts[class_label], subject_name, max_marks))
                        alert("Subject added.", "success")
                    except sqlite3.IntegrityError:
                        alert("This subject already exists for the class.", "error")
        st.dataframe(df("""SELECT c.class_name||'-'||c.section as Class, e.subject_name as Subject, e.max_marks as 'Max Marks'
                           FROM exam_subjects e JOIN classes c ON c.id=e.class_id"""), use_container_width=True, hide_index=True)

    with tabs[2]:
        exams = fetch_all("SELECT id, exam_name FROM exam_types")
        c_opts = class_options()
        if not exams or not c_opts:
            st.info("Create an exam type and class/subjects first.")
        else:
            e_opts = {e["exam_name"]: e["id"] for e in exams}
            col1, col2 = st.columns(2)
            exam_choice = col1.selectbox("Exam", list(e_opts.keys()))
            class_label = col2.selectbox("Class - Section", list(c_opts.keys()))
            subjects = fetch_all("SELECT id, subject_name, max_marks FROM exam_subjects WHERE class_id=?", (c_opts[class_label],))
            students = fetch_all("SELECT id, full_name FROM students WHERE class_id=? AND status='Active' ORDER BY full_name", (c_opts[class_label],))
            if subjects and students:
                subject_choice = st.selectbox("Subject", [f"{s['subject_name']} (Max {s['max_marks']:.0f})" for s in subjects])
                sub_idx = [f"{s['subject_name']} (Max {s['max_marks']:.0f})" for s in subjects].index(subject_choice)
                subject = subjects[sub_idx]
                with st.form("marks_form"):
                    marks_input = {}
                    for stu in students:
                        existing = fetch_one("SELECT marks_obtained FROM marks WHERE exam_id=? AND student_id=? AND subject_id=?",
                                              (e_opts[exam_choice], stu["id"], subject["id"]))
                        marks_input[stu["id"]] = st.number_input(
                            stu["full_name"], min_value=0.0, max_value=float(subject["max_marks"]),
                            value=float(existing["marks_obtained"]) if existing else 0.0, key=f"mk_{stu['id']}"
                        )
                    submitted = st.form_submit_button("Save Marks", use_container_width=True)
                    if submitted:
                        for stu_id, marks in marks_input.items():
                            run("""INSERT INTO marks (exam_id, student_id, subject_id, marks_obtained)
                                   VALUES (?,?,?,?)
                                   ON CONFLICT(exam_id, student_id, subject_id) DO UPDATE SET marks_obtained=excluded.marks_obtained""",
                                (e_opts[exam_choice], stu_id, subject["id"], marks))
                        alert("Marks saved successfully.", "success")
            else:
                st.info("No subjects or students found for this class.")

    with tabs[3]:
        exams = fetch_all("SELECT id, exam_name FROM exam_types")
        all_students = fetch_all("SELECT id, full_name, admission_no, class_id FROM students WHERE status='Active' ORDER BY full_name")
        if exams and all_students:
            e_opts = {e["exam_name"]: e["id"] for e in exams}
            s_opts = {f"{s['full_name']} ({s['admission_no']})": s for s in all_students}
            col1, col2 = st.columns(2)
            exam_choice = col1.selectbox("Exam", list(e_opts.keys()), key="result_exam")
            student_choice = col2.selectbox("Student", list(s_opts.keys()), key="result_student")
            stu = s_opts[student_choice]

            result_df = df("""
                SELECT es.subject_name as Subject, m.marks_obtained as Obtained, es.max_marks as Max
                FROM marks m JOIN exam_subjects es ON es.id = m.subject_id
                WHERE m.exam_id = ? AND m.student_id = ?
            """, (e_opts[exam_choice], stu["id"]))

            if not result_df.empty:
                total_obtained = result_df["Obtained"].sum()
                total_max = result_df["Max"].sum()
                pct = round((total_obtained / total_max) * 100, 2) if total_max else 0
                grade = grade_for(pct)
                rank_df = df("""
                    SELECT m.student_id, SUM(m.marks_obtained) as total
                    FROM marks m JOIN students s ON s.id = m.student_id
                    WHERE m.exam_id = ? AND s.class_id = ?
                    GROUP BY m.student_id ORDER BY total DESC
                """, (e_opts[exam_choice], stu["class_id"]))
                rank = int(rank_df.reset_index(drop=True).index[rank_df["student_id"] == stu["id"]][0]) + 1 if not rank_df.empty else "-"

                st.dataframe(result_df, use_container_width=True, hide_index=True)
                m1, m2, m3, m4 = st.columns(4)
                m1.metric("Total", f"{total_obtained:.0f}/{total_max:.0f}")
                m2.metric("Percentage", f"{pct}%")
                m3.metric("Grade", grade)
                m4.metric("Class Rank", rank)

                settings = fetch_one("SELECT * FROM settings WHERE id = 1")
                card_html = build_report_card_html(stu, settings, exam_choice, result_df, total_obtained, total_max, pct, grade, rank)
                st.download_button("⬇️ Download Report Card", card_html, file_name=f"report_card_{stu['admission_no']}.html", mime="text/html")
            else:
                st.info("No marks recorded yet for this student/exam.")
        else:
            st.info("Add exams, subjects, students and marks first.")


def build_report_card_html(student, settings, exam_name, result_df, total, max_total, pct, grade, rank):
    rows = "".join(
        f"<tr><td>{r.Subject}</td><td>{r.Obtained:.0f}</td><td>{r.Max:.0f}</td></tr>"
        for r in result_df.itertuples()
    )
    return f"""
    <html><head><meta charset="utf-8"><style>
    body {{ font-family: Arial, sans-serif; padding: 30px; }}
    table {{ width:100%; border-collapse: collapse; margin-top:15px;}}
    th, td {{ border: 1px solid #ccc; padding: 8px; text-align:left; }}
    </style></head><body>
    <h2>{settings['school_name']}</h2>
    <h3>Report Card &mdash; {exam_name}</h3>
    <p>Name: <b>{student['full_name']}</b> &nbsp; Admission No: <b>{student['admission_no']}</b></p>
    <table><tr><th>Subject</th><th>Marks Obtained</th><th>Max Marks</th></tr>{rows}</table>
    <p style="margin-top:15px;">Total: <b>{total:.0f}/{max_total:.0f}</b> &nbsp; Percentage: <b>{pct}%</b>
    &nbsp; Grade: <b>{grade}</b> &nbsp; Rank: <b>{rank}</b></p>
    </body></html>
    """


# ==============================================================================
# TEACHER MANAGEMENT
# ==============================================================================

def page_teachers():
    page_header("🧑‍🏫 Teacher Management", "Profiles, qualifications, salary and experience")
    tabs = st.tabs(["➕ Add Teacher", "📋 Teacher List"])

    with tabs[0]:
        with st.form("teacher_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            full_name = col1.text_input("Full Name *")
            gender = col2.selectbox("Gender", ["Male", "Female", "Other"])
            phone = col3.text_input("Phone *")
            col4, col5 = st.columns(2)
            qualification = col4.text_input("Qualification")
            subject_spec = col5.text_input("Subject Specialization")
            col6, col7 = st.columns(2)
            experience = col6.number_input("Experience (years)", min_value=0.0, step=0.5)
            salary = col7.number_input("Salary", min_value=0.0, step=500.0)
            email = st.text_input("Email")
            address = st.text_area("Address")
            submitted = st.form_submit_button("Add Teacher", use_container_width=True)
            if submitted:
                if not full_name or not phone:
                    alert("Name and Phone are required.", "error")
                else:
                    code = next_employee_code("TCH", "teachers")
                    run("""INSERT INTO teachers (employee_code, full_name, gender, qualification,
                           subject_specialization, phone, email, address, experience_years, salary)
                           VALUES (?,?,?,?,?,?,?,?,?,?)""",
                        (code, full_name, gender, qualification, subject_spec, phone, email, address, experience, salary))
                    alert(f"Teacher added successfully. Employee Code: {code}", "success")

    with tabs[1]:
        t_df = df("""SELECT employee_code as Code, full_name as Name, qualification as Qualification,
                            subject_specialization as Subject, phone as Phone, experience_years as Experience,
                            salary as Salary, status as Status FROM teachers ORDER BY full_name""")
        st.dataframe(t_df, use_container_width=True, hide_index=True)
        if not t_df.empty:
            st.download_button("⬇️ Export Teacher List", to_excel_bytes(t_df, "Teachers"), file_name="teachers.xlsx")


# ==============================================================================
# STAFF MANAGEMENT
# ==============================================================================

def page_staff():
    page_header("👷 Staff Management", "Office staff, peons, drivers, cleaners")
    tabs = st.tabs(["➕ Add Staff", "📋 Staff List"])

    with tabs[0]:
        with st.form("staff_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            full_name = col1.text_input("Full Name *")
            designation = col2.selectbox("Designation", ["Office Staff", "Peon", "Driver", "Cleaner", "Security", "Other"])
            phone = col3.text_input("Phone *")
            salary = st.number_input("Salary", min_value=0.0, step=500.0)
            address = st.text_area("Address")
            submitted = st.form_submit_button("Add Staff", use_container_width=True)
            if submitted:
                if not full_name or not phone:
                    alert("Name and Phone are required.", "error")
                else:
                    code = next_employee_code("STF", "staff")
                    run("""INSERT INTO staff (employee_code, full_name, designation, phone, address, salary)
                           VALUES (?,?,?,?,?,?)""", (code, full_name, designation, phone, address, salary))
                    alert(f"Staff added successfully. Employee Code: {code}", "success")

    with tabs[1]:
        s_df = df("""SELECT employee_code as Code, full_name as Name, designation as Designation,
                            phone as Phone, salary as Salary, status as Status FROM staff ORDER BY full_name""")
        st.dataframe(s_df, use_container_width=True, hide_index=True)
        if not s_df.empty:
            st.download_button("⬇️ Export Staff List", to_excel_bytes(s_df, "Staff"), file_name="staff.xlsx")


# ==============================================================================
# LIBRARY
# ==============================================================================

def page_library():
    page_header("📚 Library Management", "Books, categories, issue/return and fines")
    tabs = st.tabs(["📖 Books", "📤 Issue Book", "📥 Return Book", "🔍 Search"])

    with tabs[0]:
        with st.form("book_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            title = col1.text_input("Book Title *")
            author = col2.text_input("Author")
            category = col3.text_input("Category")
            copies = st.number_input("Total Copies", min_value=1, value=1, step=1)
            submitted = st.form_submit_button("Add Book", use_container_width=True)
            if submitted:
                if not title:
                    alert("Book title is required.", "error")
                else:
                    code = next_book_code()
                    run("""INSERT INTO library_books (book_code, title, author, category, total_copies, available_copies)
                           VALUES (?,?,?,?,?,?)""", (code, title, author, category, copies, copies))
                    alert(f"Book added successfully. Code: {code}", "success")
        st.dataframe(df("SELECT book_code as Code, title as Title, author as Author, category as Category, total_copies as Total, available_copies as Available FROM library_books"),
                     use_container_width=True, hide_index=True)

    with tabs[1]:
        books = fetch_all("SELECT id, title, available_copies FROM library_books WHERE available_copies > 0")
        students = fetch_all("SELECT id, full_name, admission_no FROM students WHERE status='Active' ORDER BY full_name")
        if books and students:
            b_opts = {f"{b['title']} ({b['available_copies']} available)": b["id"] for b in books}
            s_opts = {f"{s['full_name']} ({s['admission_no']})": s["id"] for s in students}
            with st.form("issue_form", clear_on_submit=True):
                book_choice = st.selectbox("Book", list(b_opts.keys()))
                student_choice = st.selectbox("Issue To (Student)", list(s_opts.keys()))
                due_date = st.date_input("Due Date", value=date.today() + timedelta(days=14))
                submitted = st.form_submit_button("Issue Book", use_container_width=True)
                if submitted:
                    book_id = b_opts[book_choice]
                    run("INSERT INTO book_issues (book_id, student_id, due_date) VALUES (?,?,?)",
                        (book_id, s_opts[student_choice], due_date.isoformat()))
                    run("UPDATE library_books SET available_copies = available_copies - 1 WHERE id = ?", (book_id,))
                    alert("Book issued successfully.", "success")
        else:
            st.info("No available books or active students found.")

    with tabs[2]:
        issued = fetch_all("""SELECT bi.id, lb.title, s.full_name, bi.due_date, bi.book_id
                               FROM book_issues bi JOIN library_books lb ON lb.id = bi.book_id
                               LEFT JOIN students s ON s.id = bi.student_id
                               WHERE bi.status = 'Issued'""")
        if issued:
            i_opts = {f"{i['title']} → {i['full_name']} (Due {i['due_date']})": i for i in issued}
            choice = st.selectbox("Select Issued Book", list(i_opts.keys()))
            rec = i_opts[choice]
            today = date.today()
            due = datetime.strptime(rec["due_date"], "%Y-%m-%d").date()
            overdue_days = max((today - due).days, 0)
            fine = overdue_days * 5
            st.info(f"Overdue Days: {overdue_days} · Fine: ₹{fine}")
            if st.button("Confirm Return", use_container_width=True):
                run("UPDATE book_issues SET status='Returned', return_date=?, fine=? WHERE id=?",
                    (today.isoformat(), fine, rec["id"]))
                run("UPDATE library_books SET available_copies = available_copies + 1 WHERE id = ?", (rec["book_id"],))
                alert("Book returned successfully.", "success")
        else:
            st.info("No books currently issued.")

    with tabs[3]:
        q = st.text_input("Search books by title, author or category")
        if q:
            res = df("SELECT book_code as Code, title as Title, author as Author, category as Category, available_copies as Available FROM library_books WHERE title LIKE ? OR author LIKE ? OR category LIKE ?",
                      (f"%{q}%", f"%{q}%", f"%{q}%"))
            st.dataframe(res, use_container_width=True, hide_index=True)


# ==============================================================================
# TRANSPORT
# ==============================================================================

def page_transport():
    page_header("🚌 Transport Management", "Vehicles, drivers, routes and pickup points")
    tabs = st.tabs(["🚐 Vehicles", "🛣️ Routes", "🎓 Student Assignment"])

    with tabs[0]:
        with st.form("vehicle_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            vehicle_no = col1.text_input("Vehicle Number *")
            driver_name = col2.text_input("Driver Name")
            driver_phone = col3.text_input("Driver Phone")
            capacity = st.number_input("Capacity", min_value=1, value=30)
            submitted = st.form_submit_button("Add Vehicle", use_container_width=True)
            if submitted:
                if not vehicle_no:
                    alert("Vehicle number is required.", "error")
                else:
                    try:
                        run("INSERT INTO transport_vehicles (vehicle_no, driver_name, driver_phone, capacity) VALUES (?,?,?,?)",
                            (vehicle_no, driver_name, driver_phone, capacity))
                        alert("Vehicle added.", "success")
                    except sqlite3.IntegrityError:
                        alert("Vehicle number already exists.", "error")
        st.dataframe(df("SELECT vehicle_no as 'Vehicle No', driver_name as Driver, driver_phone as Phone, capacity as Capacity FROM transport_vehicles"),
                     use_container_width=True, hide_index=True)

    with tabs[1]:
        vehicles = fetch_all("SELECT id, vehicle_no FROM transport_vehicles")
        v_opts = {v["vehicle_no"]: v["id"] for v in vehicles}
        with st.form("route_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            route_name = col1.text_input("Route Name *")
            vehicle_choice = col2.selectbox("Vehicle", ["None"] + list(v_opts.keys()))
            pickup_point = col3.text_input("Pickup Point")
            fare = st.number_input("Monthly Fare", min_value=0.0, step=50.0)
            submitted = st.form_submit_button("Add Route", use_container_width=True)
            if submitted:
                if not route_name:
                    alert("Route name is required.", "error")
                else:
                    run("INSERT INTO transport_routes (route_name, vehicle_id, pickup_point, fare) VALUES (?,?,?,?)",
                        (route_name, v_opts.get(vehicle_choice), pickup_point, fare))
                    alert("Route added.", "success")
        st.dataframe(df("""SELECT r.route_name as Route, COALESCE(v.vehicle_no,'-') as Vehicle,
                                  r.pickup_point as 'Pickup Point', r.fare as Fare
                           FROM transport_routes r LEFT JOIN transport_vehicles v ON v.id=r.vehicle_id"""),
                     use_container_width=True, hide_index=True)

    with tabs[2]:
        st.dataframe(df("""SELECT s.full_name as Student, s.admission_no as 'Admission No', r.route_name as Route,
                                  r.pickup_point as 'Pickup Point'
                           FROM students s JOIN transport_routes r ON r.id = s.route_id
                           WHERE s.transport_required = 1"""), use_container_width=True, hide_index=True)


# ==============================================================================
# HOSTEL
# ==============================================================================

def page_hostel():
    page_header("🏠 Hostel Management", "Rooms, students and room allocation")
    tabs = st.tabs(["🛏️ Rooms", "🎓 Allocate Room", "📋 Allocation List"])

    with tabs[0]:
        with st.form("room_form", clear_on_submit=True):
            col1, col2, col3 = st.columns(3)
            room_no = col1.text_input("Room Number *")
            room_type = col2.selectbox("Room Type", ["Single", "Double", "Dormitory"])
            capacity = col3.number_input("Capacity", min_value=1, value=4)
            submitted = st.form_submit_button("Add Room", use_container_width=True)
            if submitted:
                if not room_no:
                    alert("Room number is required.", "error")
                else:
                    try:
                        run("INSERT INTO hostel_rooms (room_no, room_type, capacity) VALUES (?,?,?)",
                            (room_no, room_type, capacity))
                        alert("Room added.", "success")
                    except sqlite3.IntegrityError:
                        alert("Room number already exists.", "error")
        st.dataframe(df("SELECT room_no as Room, room_type as Type, capacity as Capacity, occupied as Occupied FROM hostel_rooms"),
                     use_container_width=True, hide_index=True)

    with tabs[1]:
        rooms = fetch_all("SELECT id, room_no, capacity, occupied FROM hostel_rooms WHERE occupied < capacity")
        students = fetch_all("""SELECT id, full_name, admission_no FROM students
                                 WHERE status='Active' AND hostel_required=1
                                 AND id NOT IN (SELECT student_id FROM hostel_allocations WHERE status='Active')""")
        if rooms and students:
            r_opts = {f"{r['room_no']} ({r['occupied']}/{r['capacity']})": r["id"] for r in rooms}
            s_opts = {f"{s['full_name']} ({s['admission_no']})": s["id"] for s in students}
            with st.form("allocate_form", clear_on_submit=True):
                room_choice = st.selectbox("Room", list(r_opts.keys()))
                student_choice = st.selectbox("Student", list(s_opts.keys()))
                submitted = st.form_submit_button("Allocate Room", use_container_width=True)
                if submitted:
                    run("INSERT INTO hostel_allocations (room_id, student_id) VALUES (?,?)",
                        (r_opts[room_choice], s_opts[student_choice]))
                    run("UPDATE hostel_rooms SET occupied = occupied + 1 WHERE id = ?", (r_opts[room_choice],))
                    alert("Room allocated successfully.", "success")
        else:
            st.info("No available rooms or students requiring hostel allocation.")

    with tabs[2]:
        st.dataframe(df("""SELECT s.full_name as Student, hr.room_no as Room, hr.room_type as Type,
                                  ha.allocation_date as 'Allocated On'
                           FROM hostel_allocations ha
                           JOIN hostel_rooms hr ON hr.id = ha.room_id
                           JOIN students s ON s.id = ha.student_id
                           WHERE ha.status='Active'"""), use_container_width=True, hide_index=True)


# ==============================================================================
# NOTICE BOARD
# ==============================================================================

def page_notices():
    page_header("🔔 Notice Board", "School notices, holidays and events")
    tabs = st.tabs(["➕ Post Notice", "📋 All Notices"])

    with tabs[0]:
        with st.form("notice_form", clear_on_submit=True):
            title = st.text_input("Title *")
            notice_type = st.selectbox("Type", ["Notice", "Holiday", "Event"])
            notice_date = st.date_input("Date", value=date.today())
            description = st.text_area("Description")
            submitted = st.form_submit_button("Post", use_container_width=True)
            if submitted:
                if not title:
                    alert("Title is required.", "error")
                else:
                    run("INSERT INTO notices (title, description, notice_type, notice_date, posted_by) VALUES (?,?,?,?,?)",
                        (title, description, notice_type, notice_date.isoformat(), st.session_state.user["full_name"]))
                    alert("Notice posted successfully.", "success")

    with tabs[1]:
        filter_type = st.selectbox("Filter by Type", ["All", "Notice", "Holiday", "Event"])
        query = "SELECT * FROM notices"
        params = ()
        if filter_type != "All":
            query += " WHERE notice_type = ?"
            params = (filter_type,)
        query += " ORDER BY notice_date DESC"
        for n in fetch_all(query, params):
            icon = {"Notice": "📢", "Holiday": "🏖️", "Event": "🎉"}.get(n["notice_type"], "📌")
            with st.container():
                st.markdown(f"""
                <div class="section-card">
                <b>{icon} {n['title']}</b> &nbsp; <span class="badge badge-orange">{n['notice_type']}</span>
                &nbsp; <span style="color:#888;">{n['notice_date']}</span>
                <p>{n['description'] or ''}</p>
                <span style="font-size:12px;color:#999;">Posted by {n['posted_by'] or '-'}</span>
                </div>
                """, unsafe_allow_html=True)


# ==============================================================================
# CERTIFICATES
# ==============================================================================

def page_certificates():
    page_header("📜 Certificates", "Bonafide, Transfer and Character Certificates")
    all_students = fetch_all("SELECT id, full_name, admission_no FROM students ORDER BY full_name")
    options = {f"{s['full_name']} ({s['admission_no']})": s["id"] for s in all_students}
    if not options:
        st.info("No students found.")
        return

    choice = st.selectbox("Select Student", list(options.keys()))
    cert_type = st.selectbox("Certificate Type", ["Bonafide Certificate", "Transfer Certificate", "Character Certificate"])
    extra_note = st.text_input("Additional Note (optional)")

    if st.button("Generate Certificate", use_container_width=True):
        sid = options[choice]
        rec = fetch_one("SELECT * FROM students WHERE id = ?", (sid,))
        settings = fetch_one("SELECT * FROM settings WHERE id = 1")
        run("INSERT INTO certificates_log (student_id, cert_type) VALUES (?, ?)", (sid, cert_type))
        cert_html = build_certificate_html(rec, settings, cert_type, extra_note)
        alert("Certificate generated successfully.", "success")
        st.download_button("⬇️ Download Certificate (HTML)", cert_html,
                            file_name=f"{cert_type.replace(' ', '_')}_{rec['admission_no']}.html", mime="text/html")

    st.divider()
    st.markdown("##### 📋 Issued Certificate Log")
    st.dataframe(df("""SELECT s.full_name as Student, cl.cert_type as 'Certificate Type', cl.issue_date as 'Issued On'
                       FROM certificates_log cl JOIN students s ON s.id = cl.student_id
                       ORDER BY cl.issue_date DESC"""), use_container_width=True, hide_index=True)


# ==============================================================================
# REPORTS
# ==============================================================================

def page_reports():
    page_header("📊 Reports", "Generate and export reports across all modules")
    report_choice = st.selectbox("Select Report", [
        "Admission Report", "Attendance Report", "Fee Report", "Exam Report",
        "Library Report", "Teacher Report", "Salary Report",
    ])

    if report_choice == "Admission Report":
        d = df("""SELECT admission_no as 'Admission No', full_name as Name, admission_date as 'Admission Date',
                         c.class_name||'-'||c.section as Class
                  FROM students s LEFT JOIN classes c ON c.id=s.class_id ORDER BY admission_date DESC""")
    elif report_choice == "Attendance Report":
        d = df("""SELECT s.full_name as Student, sa.att_date as Date, sa.status as Status
                  FROM student_attendance sa JOIN students s ON s.id=sa.student_id ORDER BY sa.att_date DESC""")
    elif report_choice == "Fee Report":
        d = df("""SELECT fp.receipt_no as Receipt, s.full_name as Student, fp.fee_head as 'Fee Head',
                         fp.amount_paid as Amount, fp.payment_mode as Mode, fp.payment_date as Date
                  FROM fee_payments fp JOIN students s ON s.id=fp.student_id ORDER BY fp.payment_date DESC""")
    elif report_choice == "Exam Report":
        d = df("""SELECT et.exam_name as Exam, s.full_name as Student, es.subject_name as Subject,
                         m.marks_obtained as Marks, es.max_marks as 'Max Marks'
                  FROM marks m
                  JOIN exam_types et ON et.id=m.exam_id
                  JOIN students s ON s.id=m.student_id
                  JOIN exam_subjects es ON es.id=m.subject_id""")
    elif report_choice == "Library Report":
        d = df("""SELECT lb.title as Book, s.full_name as 'Issued To', bi.issue_date as 'Issue Date',
                         bi.due_date as 'Due Date', bi.status as Status, bi.fine as Fine
                  FROM book_issues bi JOIN library_books lb ON lb.id=bi.book_id
                  LEFT JOIN students s ON s.id=bi.student_id ORDER BY bi.issue_date DESC""")
    elif report_choice == "Teacher Report":
        d = df("""SELECT employee_code as Code, full_name as Name, qualification as Qualification,
                         subject_specialization as Subject, experience_years as Experience, status as Status
                  FROM teachers""")
    else:  # Salary Report
        t = df("SELECT employee_code as Code, full_name as Name, 'Teacher' as Type, salary as Salary FROM teachers")
        s = df("SELECT employee_code as Code, full_name as Name, 'Staff' as Type, salary as Salary FROM staff")
        d = pd.concat([t, s], ignore_index=True)

    st.dataframe(d, use_container_width=True, hide_index=True)
    if not d.empty:
        st.download_button("⬇️ Export to Excel", to_excel_bytes(d, report_choice[:28]),
                            file_name=f"{report_choice.replace(' ', '_').lower()}.xlsx")
    else:
        st.info("No data available for this report yet.")


# ==============================================================================
# GLOBAL SEARCH
# ==============================================================================

def page_global_search():
    page_header("🔍 Global Search", "Search across students, teachers and staff")
    q = st.text_input("Type a name, admission number, employee code or phone number")
    if not q:
        return
    like = f"%{q}%"

    st.markdown("##### 🎓 Students")
    st.dataframe(df("""SELECT full_name as Name, admission_no as 'Admission No', guardian_phone as Phone, status as Status
                       FROM students WHERE full_name LIKE ? OR admission_no LIKE ? OR guardian_phone LIKE ?""",
                     (like, like, like)), use_container_width=True, hide_index=True)

    st.markdown("##### 🧑‍🏫 Teachers")
    st.dataframe(df("""SELECT full_name as Name, employee_code as Code, phone as Phone, status as Status
                       FROM teachers WHERE full_name LIKE ? OR employee_code LIKE ? OR phone LIKE ?""",
                     (like, like, like)), use_container_width=True, hide_index=True)

    st.markdown("##### 👷 Staff")
    st.dataframe(df("""SELECT full_name as Name, employee_code as Code, phone as Phone, status as Status
                       FROM staff WHERE full_name LIKE ? OR employee_code LIKE ? OR phone LIKE ?""",
                     (like, like, like)), use_container_width=True, hide_index=True)


# ==============================================================================
# SETTINGS
# ==============================================================================

def page_settings():
    page_header("⚙️ Settings", "School profile, session, backup and appearance")
    settings = fetch_one("SELECT * FROM settings WHERE id = 1")
    tabs = st.tabs(["🏫 School Profile", "🎨 Appearance", "💾 Backup & Restore", "👤 User Accounts", "🔑 My Account"])

    with tabs[0]:
        with st.form("settings_form"):
            col1, col2 = st.columns(2)
            school_name = col1.text_input("School Name", value=settings["school_name"])
            academic_session = col2.text_input("Academic Session", value=settings["academic_session"])
            phone = col1.text_input("Phone", value=settings["phone"] or "")
            email = col2.text_input("Email", value=settings["email"] or "")
            address = st.text_area("Address", value=settings["address"] or "")
            receipt_footer = st.text_input("Receipt Footer", value=settings["receipt_footer"] or "")
            logo = st.file_uploader("Upload Logo", type=["png", "jpg", "jpeg"])
            submitted = st.form_submit_button("Save Settings", use_container_width=True)
            if submitted:
                logo_b64 = image_to_b64(logo) if logo else settings["logo_blob"]
                run("""UPDATE settings SET school_name=?, address=?, phone=?, email=?, receipt_footer=?,
                       academic_session=?, logo_blob=? WHERE id=1""",
                    (school_name, address, phone, email, receipt_footer, academic_session, logo_b64))
                alert("Settings saved successfully.", "success")
        logo_bytes = b64_to_bytes(settings["logo_blob"])
        if logo_bytes:
            st.image(logo_bytes, width=140, caption="Current Logo")

    with tabs[1]:
        theme_choice = st.radio("Theme", ["Light", "Dark"], index=0 if settings["theme"] == "Light" else 1, horizontal=True)
        if st.button("Apply Theme"):
            run("UPDATE settings SET theme = ? WHERE id = 1", (theme_choice,))
            st.session_state.theme = theme_choice
            alert("Theme updated.", "success")
            st.rerun()

    with tabs[2]:
        st.markdown("##### 💾 Backup Database")
        with open(DB_PATH, "rb") as f:
            st.download_button("⬇️ Download Backup (school.db)", f.read(),
                                file_name=f"school_backup_{date.today()}.db", use_container_width=True)

        st.markdown("##### ♻️ Restore Database")
        restore_file = st.file_uploader("Upload a .db backup file to restore", type=["db"])
        if restore_file is not None:
            st.warning("Restoring will overwrite the current database. This cannot be undone.")
            if st.button("Confirm Restore", use_container_width=True):
                with open(DB_PATH, "wb") as f:
                    f.write(restore_file.getvalue())
                alert("Database restored successfully. Please refresh the app.", "success")

    with tabs[3]:
        if st.session_state.user["role"] != "Super Admin":
            st.info("Only Super Admin can manage user accounts.")
        else:
            st.markdown("##### ➕ Add New User")
            with st.form("user_form", clear_on_submit=True):
                col1, col2 = st.columns(2)
                username = col1.text_input("Username *")
                full_name = col2.text_input("Full Name *")
                col3, col4 = st.columns(2)
                role = col3.selectbox("Role", ROLES)
                password = col4.text_input("Password *", type="password")
                email = st.text_input("Email")
                submitted = st.form_submit_button("Create User", use_container_width=True)
                if submitted:
                    if not username or not full_name or not password:
                        alert("Username, Full Name and Password are required.", "error")
                    else:
                        try:
                            run("INSERT INTO users (username, password_hash, full_name, role, email) VALUES (?,?,?,?,?)",
                                (username, hash_pw(password), full_name, role, email))
                            alert("User created successfully.", "success")
                        except sqlite3.IntegrityError:
                            alert("Username already exists.", "error")

            st.markdown("##### 👥 Existing Users")
            all_users = fetch_all("SELECT id, username, full_name, role, active FROM users ORDER BY full_name")
            u_df = pd.DataFrame([
                {"Username": u["username"], "Name": u["full_name"], "Role": u["role"],
                 "Status": "Active" if u["active"] else "Inactive"} for u in all_users
            ])
            st.dataframe(u_df, use_container_width=True, hide_index=True)

            st.markdown("##### 🔐 Activate / Deactivate a User")
            st.caption("New accounts created via the Sign Up screen appear here — review and manage them any time.")
            non_self = [u for u in all_users if u["id"] != st.session_state.user["id"]]
            if non_self:
                u_opts = {f"{u['full_name']} ({u['username']}) · {u['role']} · {'Active' if u['active'] else 'Inactive'}": u for u in non_self}
                choice = st.selectbox("Select User", list(u_opts.keys()))
                target = u_opts[choice]
                col_a, col_b = st.columns(2)
                if target["active"]:
                    if col_a.button("🚫 Deactivate User", use_container_width=True):
                        set_user_active(target["id"], False)
                        alert(f"{target['full_name']} has been deactivated and can no longer log in.", "success")
                        st.rerun()
                else:
                    if col_a.button("✅ Activate User", use_container_width=True):
                        set_user_active(target["id"], True)
                        alert(f"{target['full_name']} has been activated.", "success")
                        st.rerun()
            else:
                st.caption("No other user accounts yet.")

    with tabs[4]:
        st.markdown("##### 🔑 Change My Password")
        st.caption(f"Logged in as {st.session_state.user['full_name']} ({st.session_state.user['username']})")
        with st.form("change_password_form", clear_on_submit=True):
            current_password = st.text_input("Current Password", type="password")
            col1, col2 = st.columns(2)
            new_password = col1.text_input("New Password", type="password")
            confirm_password = col2.text_input("Confirm New Password", type="password")
            submitted = st.form_submit_button("Update Password", use_container_width=True)
            if submitted:
                if not current_password or not new_password or not confirm_password:
                    alert("Please fill in all three fields.", "error")
                else:
                    ok, msg = change_password(
                        st.session_state.user["id"], current_password, new_password, confirm_password
                    )
                    alert(msg, "success" if ok else "error")


# ==============================================================================
# MAIN APP CONTROLLER
# ==============================================================================

def sidebar_menu():
    settings = fetch_one("SELECT * FROM settings WHERE id = 1")
    with st.sidebar:
        st.markdown(f"### 🏫 {APP_NAME}")
        st.caption(settings["school_name"])
        st.markdown(f"**{st.session_state.user['full_name']}**")
        st.caption(f"Role: {st.session_state.user['role']}")
        st.divider()

        all_modules = [
            ("Dashboard", "📊"), ("Students", "🎓"), ("Classes", "🏷️"),
            ("Attendance", "📅"), ("Fees", "💰"), ("Exams", "📝"),
            ("Teachers", "🧑‍🏫"), ("Staff", "👷"), ("Library", "📚"),
            ("Transport", "🚌"), ("Hostel", "🏠"), ("Notice Board", "🔔"),
            ("Certificates", "📜"), ("Reports", "📊"), ("Global Search", "🔍"),
            ("Settings", "⚙️"),
        ]
        allowed = [m for m in all_modules if has_access(st.session_state.user["role"], m[0])]
        labels = [f"{icon} {name}" for name, icon in allowed]
        names = [name for name, icon in allowed]

        default_idx = 0
        if "nav_override" in st.session_state and st.session_state.nav_override in names:
            default_idx = names.index(st.session_state.nav_override)
            del st.session_state.nav_override

        choice = st.radio("Navigate", labels, index=default_idx, label_visibility="collapsed")
        selected_module = names[labels.index(choice)]

        st.divider()
        lic = get_license_status()
        if lic["status"] == "trial":
            st.info(f"🕒 Trial: {lic['days_left']} day(s) left")
        elif lic["status"] == "activated":
            st.success(f"✅ Licensed · {lic['days_left']} day(s) remaining")

        if st.button("🚪 Logout", use_container_width=True):
            del st.session_state.user
            st.rerun()

        return selected_module


def route(module):
    if module == "Dashboard":
        page_dashboard()
    elif module == "Students":
        page_students()
    elif module == "Classes":
        page_classes()
    elif module == "Attendance":
        page_attendance()
    elif module == "Fees":
        page_fees()
    elif module == "Exams":
        page_exams()
    elif module == "Teachers":
        page_teachers()
    elif module == "Staff":
        page_staff()
    elif module == "Library":
        page_library()
    elif module == "Transport":
        page_transport()
    elif module == "Hostel":
        page_hostel()
    elif module == "Notice Board":
        page_notices()
    elif module == "Certificates":
        page_certificates()
    elif module == "Reports":
        page_reports()
    elif module == "Global Search":
        page_global_search()
    elif module == "Settings":
        page_settings()


def main():
    st.set_page_config(page_title=APP_NAME, page_icon="🏫", layout="wide", initial_sidebar_state="expanded")
    st.markdown(LIGHT_BLUE_SIDEBAR_CSS, unsafe_allow_html=True)
    init_db()

    if "user" not in st.session_state:
        screen_login()
        return

    lic = get_license_status()
    if lic["status"] in ("trial_expired", "expired"):
        if st.session_state.user["role"] != "Super Admin":
            inject_css()
            st.error("The software license has expired. Please contact your Super Admin to activate it.")
            if st.button("Logout"):
                del st.session_state.user
                st.rerun()
            return
        screen_activation(lic)
        return

    inject_css()
    module = sidebar_menu()
    route(module)


if __name__ == "__main__":
    main()
