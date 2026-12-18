import streamlit as st
import pandas as pd

from backend.resume_parser import extract_text_from_pdf
from backend.skill_extractor import extract_skills
from backend.recommender import recommend_jobs
from backend.ats_scorer import calculate_ats_score
from backend.skill_gap import calculate_skill_gap
from backend.career_insights import generate_career_insights
from backend.learning_recommendations import recommend_learning_skills
from backend.analytics import get_skill_statistics
from backend.job_filter import filter_jobs
from utils.report_generator import generate_analysis_report

from backend.history_manager import (
    init_db,
    save_history,
    get_history,
    get_report,
    delete_history
)

from backend.user_auth import (
    init_users_db,
    register_user,
    login_user,
    change_password,
    get_user_by_email,
    reset_password_by_email
)

from backend.password_reset import generate_otp, otp_expiry
from backend.email_sender import send_otp_email, _load_local_env
from datetime import datetime
import hmac
import os

# Pick up local .env values (Streamlit Cloud injects secrets as env vars).
_load_local_env()


# =========================================================
# PAGE CONFIGURATION
# =========================================================

st.set_page_config(
    page_title="CareerMatch AI",
    page_icon="🤖",
    layout="wide",
    initial_sidebar_state="expanded"
)


# =========================================================
# DATABASE INITIALIZATION
# =========================================================

init_db()
init_users_db()


# =========================================================
# CUSTOM CSS
# =========================================================

st.markdown(
    """
    <style>
    .main {
        padding-top: 1rem;
    }

    .block-container {
        max-width: 1400px;
        padding-top: 2rem;
        padding-bottom: 3rem;
    }

    .hero-box {
        padding: 55px 30px 48px 30px;
        border-radius: 26px;
        background: linear-gradient(125deg, #4f46e5 0%, #6366f1 45%, #9333ea 100%);
        color: white;
        text-align: center;
        margin-bottom: 18px;
        box-shadow: 0 18px 45px rgba(79, 70, 229, 0.25);
    }

    .hero-box h1 {
        font-size: 3.2rem;
        font-weight: 800;
        letter-spacing: -1px;
        margin-bottom: 10px;
    }

    .hero-box p {
        font-size: 1.1rem;
        opacity: 0.92;
    }

    .eyebrow {
        color: #6366f1;
        font-size: 0.82rem;
        font-weight: 800;
        letter-spacing: 1.4px;
        text-transform: uppercase;
        margin-top: 28px;
    }

    .landing-heading {
        font-size: 2.45rem;
        font-weight: 800;
        line-height: 1.15;
        margin: 6px 0 12px 0;
    }

    .landing-subtitle {
        font-size: 1.08rem;
        color: #64748b;
        line-height: 1.7;
        max-width: 850px;
    }

    .feature-card {
        padding: 24px 22px;
        min-height: 165px;
        border: 1px solid #e2e8f0;
        border-radius: 18px;
        background: linear-gradient(180deg, #ffffff 0%, #f8fafc 100%);
        box-shadow: 0 8px 24px rgba(15, 23, 42, 0.06);
    }

    .feature-icon {
        font-size: 1.8rem;
    }

    .feature-card h3 {
        font-size: 1.08rem;
        margin: 12px 0 8px 0;
    }

    .feature-card p {
        color: #64748b;
        font-size: 0.92rem;
        line-height: 1.5;
    }

    .trust-strip {
        padding: 18px 22px;
        border-radius: 16px;
        background: #eef2ff;
        border: 1px solid #c7d2fe;
        color: #3730a3;
        text-align: center;
        margin: 28px 0;
    }

    .section-title {
        font-size: 26px;
        font-weight: 700;
        margin-top: 25px;
        margin-bottom: 15px;
    }

    div.stButton > button {
        border-radius: 10px;
        font-weight: 600;
        min-height: 42px;
    }

    .main { background: linear-gradient(135deg, #f8fbff 0%, #ffffff 45%, #f7f4ff 100%); }
    .block-container { max-width: 1450px; padding-top: 1.4rem; }
    .dashboard-top { display:flex; justify-content:space-between; align-items:center; padding:24px 28px; border-radius:22px; background:linear-gradient(120deg,#eef4ff,#ffffff,#f4efff); border:1px solid #e2e8f0; margin-bottom:20px; }
    .dashboard-top h1 { margin:3px 0 5px; color:#102a56; font-size:2rem; }
    .dashboard-top p { margin:0; color:#64748b; }
    .dashboard-badge { padding:10px 16px; border-radius:30px; background:#e8eaff; color:#3730a3; font-weight:700; }
    .mini-label { color:#4f46e5; font-size:11px; letter-spacing:1.3px; font-weight:800; }
    .success-banner { display:flex; gap:14px; align-items:center; padding:15px 20px; border-radius:14px; background:linear-gradient(90deg,#e8fff5,#f1fffa); border:1px solid #bcebd8; color:#166534; margin:18px 0; }
    .success-banner span { display:block; font-size:12px; margin-top:3px; color:#166047; }
    .success-symbol { width:32px; height:32px; display:grid; place-items:center; border-radius:50%; background:#10b981; color:white; font-weight:900; font-size:20px; }
    .section-heading { font-size:23px; font-weight:800; color:#12305e; margin:25px 0 12px; }
    .metric-card, .insight-card { min-height:116px; padding:18px; border-radius:17px; border:1px solid #e4eaf5; box-shadow:0 6px 20px rgba(31,41,55,.05); background:white; }
    .metric-card.purple, .insight-card.purple { background:linear-gradient(145deg,#f5f1ff,#ffffff); }
    .metric-card.blue, .insight-card.blue { background:linear-gradient(145deg,#eff6ff,#ffffff); }
    .metric-card.green, .insight-card.green { background:linear-gradient(145deg,#edfff8,#ffffff); }
    .metric-card.orange, .insight-card.orange { background:linear-gradient(145deg,#fff8eb,#ffffff); }
    .metric-label { color:#64748b; font-size:12px; font-weight:700; }
    .metric-value, .insight-value { color:#102a56; font-size:26px; font-weight:850; margin:9px 0 4px; }
    .metric-note { color:#64748b; font-size:11px; }
    .skills-panel { padding:18px; border-radius:17px; background:linear-gradient(120deg,#f4f7ff,#ffffff); border:1px solid #e2e8f8; }
    .skill-pill { display:inline-block; padding:7px 14px; border-radius:25px; margin:4px; font-size:12px; font-weight:650; }
    .skill-pill.blue { color:#3730a3; background:#e9eaff; border:1px solid #d8dcff; }
    .skill-pill.green { color:#047857; background:#dffbed; }
    .best-match-card { display:flex; align-items:center; gap:20px; padding:24px; border-radius:18px; background:linear-gradient(110deg,#edfff8,#ffffff); border:1px solid #b9ebd8; box-shadow:0 7px 24px rgba(16,185,129,.07); }
    .best-match-icon { font-size:34px; }
    .best-match-content { flex:1; }
    .best-match-content h2 { margin:3px 0 7px; color:#087f68; }
    .best-match-content p { color:#47756d; margin:0; font-size:13px; }
    .score-ring { width:110px; height:110px; border-radius:50%; display:flex; flex-direction:column; justify-content:center; align-items:center; background:radial-gradient(circle at center,#ffffff 56%,transparent 57%), conic-gradient(#10b981 0deg,#10b981 280deg,#d1fae5 280deg); }
    .score-number { font-size:23px; font-weight:850; color:#087f68; }
    .score-caption { font-size:10px; color:#47756d; }
    .panel { padding:18px; border-radius:17px; border:1px solid #e6edf5; background:#fff; min-height:210px; }
    .matched-panel { background:linear-gradient(145deg,#effff8,#ffffff); border-color:#c6f1df; }
    .missing-panel { background:linear-gradient(145deg,#fff3f6,#ffffff); border-color:#f6d6df; }
    .panel h3 { font-size:15px; margin:0 0 14px; }
    .matched-panel h3 { color:#047857; }
    .missing-panel h3 { color:#be185d; }
    .skill-row { display:flex; justify-content:space-between; font-size:12px; color:#164e63; margin-top:10px; }
    .skill-percent { font-weight:800; }
    .matched { color:#059669; }
    .missing { color:#db2777; }
    .skill-track { height:6px; background:#e5edf0; border-radius:10px; overflow:hidden; margin-top:5px; }
    .skill-fill { height:100%; border-radius:10px; }
    .matched-fill { background:#10b981; }
    .missing-fill { background:#f472b6; }
    .analytics-explanation { padding:18px; border-radius:16px; background:linear-gradient(145deg,#eff7ff,#ffffff); border:1px solid #dbeafe; margin-bottom:12px; }
    .analytics-explanation h3 { color:#1d4ed8; margin-top:0; }
    .analytics-explanation p { font-size:13px; color:#475569; line-height:1.6; }
    .job-score-card { padding:22px; border-radius:17px; background:linear-gradient(145deg,#f1f5ff,#ffffff); border:1px solid #dbe4ff; text-align:center; }
    .job-rank { color:#64748b; font-weight:700; font-size:12px; }
    .job-score { font-size:34px; font-weight:850; color:#2563eb; margin-top:5px; }
    .job-score-label { color:#64748b; font-size:12px; }
    .job-explanation { padding:13px 16px; border-radius:12px; background:#f8fafc; border-left:4px solid #6366f1; color:#475569; font-size:13px; line-height:1.8; margin-top:12px; }
    .learning-panel { padding:15px; border-radius:17px; background:linear-gradient(120deg,#fff8ed,#ffffff); border:1px solid #fde7bd; }
    .learning-item { display:flex; gap:12px; align-items:center; padding:12px; border-bottom:1px solid #f8e9d2; }
    .learning-item:last-child { border-bottom:0; }
    .learning-number { width:28px; height:28px; display:grid; place-items:center; border-radius:50%; background:#f59e0b; color:white; font-weight:800; }
    .learning-item small { color:#9a6b28; }
    .upload-empty { text-align:center; padding:55px 25px; border:2px dashed #c7d2fe; border-radius:22px; background:linear-gradient(135deg,#f5f7ff,#ffffff); }
    .upload-icon { font-size:42px; }
    .upload-empty h3 { color:#3730a3; }
    .upload-empty p { color:#64748b; }
    div[data-testid="stExpander"] { border:1px solid #e1e8f5; border-radius:16px; margin:10px 0; box-shadow:0 4px 16px rgba(15,23,42,.04); }

    /* Premium left navigation */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #f5f8ff 0%, #edf3ff 55%, #f8f5ff 100%);
        border-right: 1px solid #dbe5f5;
    }
    section[data-testid="stSidebar"] > div {
        padding: 1.2rem 0.85rem 1.5rem 0.85rem;
    }
    .sidebar-brand {
        display:flex; align-items:center; gap:10px; padding:10px 8px 20px 8px;
        border-bottom:1px solid #dbe5f5; margin-bottom:18px;
    }
    .sidebar-brand-icon {
        width:42px; height:42px; display:grid; place-items:center;
        border-radius:14px; background:linear-gradient(135deg,#6366f1,#8b5cf6);
        color:#fff; font-size:23px; box-shadow:0 8px 18px rgba(99,102,241,.24);
    }
    .sidebar-brand-title { font-size:17px; font-weight:850; color:#102a56; line-height:1.1; }
    .sidebar-brand-subtitle { font-size:10px; color:#64748b; margin-top:4px; letter-spacing:.4px; }
    .sidebar-user {
        padding:13px 12px; border:1px solid #dbe5f5; border-radius:15px;
        background:rgba(255,255,255,.7); margin-bottom:18px;
    }
    .sidebar-user strong { color:#102a56; font-size:14px; }
    .sidebar-user small { color:#64748b; font-size:11px; }
    section[data-testid="stSidebar"] div[role="radiogroup"] { gap:8px; }
    section[data-testid="stSidebar"] div[role="radiogroup"] label {
        padding:11px 12px !important; border-radius:12px; border:1px solid transparent;
        background:transparent; transition:all .2s ease;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {
        background:#e3ebff; border-color:#c7d5ff;
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] {
        background:linear-gradient(90deg,#dce6ff,#e9e5ff) !important;
        border-color:#c4d2ff !important; box-shadow:0 4px 12px rgba(99,102,241,.08);
    }
    section[data-testid="stSidebar"] div[role="radiogroup"] label p {
        color:#183565 !important; font-weight:650 !important; font-size:13px !important;
    }
    .sidebar-section-label {
        color:#64748b; font-size:10px; font-weight:850; letter-spacing:1.3px;
        margin:8px 0 8px 10px; text-transform:uppercase;
    }
    .sidebar-footer {
        margin-top:30px; padding:12px; border-radius:14px;
        background:linear-gradient(135deg,#eef2ff,#f5f3ff); border:1px solid #dddffb;
        color:#4f46e5; font-size:11px; line-height:1.6;
    }

    </style>
    """,
    unsafe_allow_html=True
)


# =========================================================
# SESSION STATE
# =========================================================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = "user"

if "saved_history_keys" not in st.session_state:
    st.session_state.saved_history_keys = set()


# =========================================================
# LOGIN / REGISTER PAGE
# =========================================================

def show_auth_page():
    """Clean landing page with separate Sign In, Register and Forgot Password views."""
    if "auth_view" not in st.session_state:
        st.session_state.auth_view = "landing"

    st.markdown(
        """
        <div class="hero-box">
            <h1>🚀 CareerMatch AI</h1>
            <p>AI Resume Analysis & Job Recommendation System</p>
        </div>
        """,
        unsafe_allow_html=True
    )

    # Simple top-right navigation
    left, sign_col, register_col = st.columns([6, 1.2, 1.2])
    with sign_col:
        if st.button("Sign In", key="top_signin_button", use_container_width=True):
            st.session_state.auth_view = "signin"
            st.rerun()
    with register_col:
        if st.button("Register", key="top_register_button", use_container_width=True):
            st.session_state.auth_view = "register"
            st.rerun()

    view = st.session_state.auth_view

    if view == "landing":
        st.markdown('<div class="eyebrow">SMART CAREER PLATFORM</div>', unsafe_allow_html=True)
        st.markdown('<div class="landing-heading">Turn your resume into your next career opportunity.</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="landing-subtitle">Analyze your resume, discover suitable job roles, identify missing skills, and create a practical learning path — all in one intelligent workspace.</div>',
            unsafe_allow_html=True
        )

        st.markdown('<div class="trust-strip">✨ Built for students, freshers, and aspiring technology professionals</div>', unsafe_allow_html=True)

        col1, col2, col3 = st.columns(3)
        cards = [
            ("📄", "Resume Intelligence", "Extract useful skills and understand the strengths of your resume."),
            ("🎯", "Smart Job Matching", "Compare your profile with relevant job roles and skill requirements."),
            ("📚", "Personal Skill Growth", "Find skill gaps and discover what to learn for your target career."),
        ]
        for col, (icon, title, description) in zip((col1, col2, col3), cards):
            with col:
                st.markdown(
                    f'<div class="feature-card"><div class="feature-icon">{icon}</div><h3>{title}</h3><p>{description}</p></div>',
                    unsafe_allow_html=True
                )

        st.markdown('<div class="eyebrow">HOW IT WORKS</div>', unsafe_allow_html=True)
        st.markdown('### Your career journey in 3 simple steps')
        step1, step2, step3 = st.columns(3)
        with step1:
            st.markdown('**01 · Upload**  \nAdd your PDF resume securely in the dashboard.')
        with step2:
            st.markdown('**02 · Analyze**  \nReview your ATS score, skills, and job matches.')
        with step3:
            st.markdown('**03 · Improve**  \nFollow suggested skills to strengthen your profile.')

        st.divider()
        cta_left, cta_right = st.columns([3, 1])
        with cta_left:
            st.markdown('### Ready to explore your career path?')
            st.caption('Create an account or sign in to access your personalized dashboard.')
        with cta_right:
            if st.button('Get Started →', key='landing_signin_button', use_container_width=True):
                st.session_state.auth_view = 'signin'
                st.rerun()
        return

    if view == "register":
        st.subheader("📝 Create your account")

        username = st.text_input("Username", key="register_username")
        email = st.text_input(
            "Email Address",
            placeholder="example@gmail.com",
            key="register_email"
        )
        password = st.text_input(
            "Password",
            type="password",
            key="register_password"
        )
        confirm_password = st.text_input(
            "Confirm Password",
            type="password",
            key="register_confirm_password"
        )

        if st.button("Create Account", key="create_account_button", use_container_width=True):
            if not username.strip() or not email.strip() or not password:
                st.warning("Please fill in all fields.")
            elif "@" not in email or "." not in email.split("@")[-1]:
                st.error("Please enter a valid email address.")
            elif password != confirm_password:
                st.error("Passwords do not match.")
            elif len(password) < 8:
                st.error("Password must contain at least 8 characters.")
            else:
                success = register_user(
                    username.strip(), password, email.strip().lower()
                )
                if success:
                    st.success("Account created successfully. Please sign in.")
                    st.session_state.auth_view = "signin"
                else:
                    st.error("Username already exists.")

        if st.button("Already have an account? Sign In", key="register_to_signin"):
            st.session_state.auth_view = "signin"
            st.rerun()
        return

    if view == "signin":
        st.subheader("🔐 Sign in to CareerMatch AI")

        if "login_method" not in st.session_state:
            st.session_state.login_method = "email"

        if st.session_state.login_method == "email":
            login_value = st.text_input(
                "Email Address",
                placeholder="example@gmail.com",
                key="login_email"
            )
        else:
            login_value = st.text_input(
                "Username",
                key="login_username"
            )

        password = st.text_input(
            "Password",
            type="password",
            key="login_password"
        )

        forgot_col, another_col = st.columns(2)
        with forgot_col:
            if st.button("Forgot Password?", key="signin_forgot_button"):
                st.session_state.auth_view = "forgot"
                st.rerun()
        with another_col:
            if st.session_state.login_method == "email":
                if st.button("Try another way", key="try_username_button"):
                    st.session_state.login_method = "username"
                    st.rerun()
            else:
                if st.button("Use email instead", key="try_email_button"):
                    st.session_state.login_method = "email"
                    st.rerun()

        if st.button("Sign In", key="sign_in_button", use_container_width=True):
            clean_value = login_value.strip()

            # Admin password comes from the environment / Streamlit secrets.
            # If CAREERMATCH_ADMIN_PASSWORD is not set, admin login is disabled.
            admin_password = os.getenv("CAREERMATCH_ADMIN_PASSWORD", "")
            if (
                clean_value == "admin"
                and admin_password
                and hmac.compare_digest(password, admin_password)
            ):
                st.session_state.logged_in = True
                st.session_state.username = "admin"
                st.session_state.role = "admin"
                st.success("Administrator login successful.")
                st.rerun()
            else:
                username = clean_value
                if st.session_state.login_method == "email":
                    username = get_user_by_email(clean_value.lower())

                if username:
                    user = login_user(username, password)
                else:
                    user = None

                if user:
                    st.session_state.logged_in = True
                    st.session_state.username = user[0]
                    st.session_state.role = user[1]
                    st.success("Login successful.")
                    st.rerun()
                else:
                    st.error("Invalid email/username or password.")

        if st.button("New user? Create an account", key="signin_to_register"):
            st.session_state.auth_view = "register"
            st.rerun()
        return

    # Forgot password view
    st.subheader("🔑 Reset your password")
    st.caption("We will send a one-time password (OTP) to your registered email.")

    email = st.text_input(
        "Registered Email Address",
        placeholder="example@gmail.com",
        key="forgot_email"
    )

    if st.button("Send OTP", key="send_otp_button", use_container_width=True):
        clean_email = email.strip().lower()
        username = get_user_by_email(clean_email)

        if not clean_email:
            st.warning("Please enter your registered email.")
        elif not username:
            st.error("No account found with this email.")
        else:
            otp = generate_otp()
            success, message = send_otp_email(clean_email, otp)

            if success:
                st.session_state.reset_email = clean_email
                st.session_state.reset_otp = otp
                st.session_state.reset_expiry = otp_expiry()
                st.session_state.otp_sent = True
                st.success("OTP sent. Check your email inbox or spam folder.")
            else:
                st.error(f"Unable to send OTP: {message}")

    if st.session_state.get("otp_sent", False):
        st.divider()
        st.subheader("🔢 Verify OTP")

        entered_otp = st.text_input(
            "Enter OTP",
            max_chars=6,
            key="entered_otp"
        )
        new_password = st.text_input(
            "New Password",
            type="password",
            key="reset_new_password"
        )
        confirm_password = st.text_input(
            "Confirm New Password",
            type="password",
            key="reset_confirm_password"
        )

        if st.button(
            "Verify OTP & Reset Password",
            key="verify_reset_button",
            use_container_width=True
        ):
            current_time = datetime.now()
            expiry_time = st.session_state.reset_expiry

            if current_time > expiry_time:
                st.error("OTP has expired. Please request a new OTP.")
            elif entered_otp != st.session_state.reset_otp:
                st.error("Invalid OTP.")
            elif not new_password or not confirm_password:
                st.warning("Please fill in both password fields.")
            elif new_password != confirm_password:
                st.error("Passwords do not match.")
            elif len(new_password) < 8:
                st.error("Password must contain at least 8 characters.")
            else:
                success = reset_password_by_email(
                    st.session_state.reset_email, new_password
                )

                if success:
                    st.success("Password reset successfully. Please sign in.")
                    for key in [
                        "otp_sent", "reset_otp", "reset_expiry", "reset_email"
                    ]:
                        st.session_state.pop(key, None)
                    st.session_state.auth_view = "signin"
                else:
                    st.error("Password reset failed.")

    if st.button("Back to Sign In", key="forgot_to_signin"):
        st.session_state.auth_view = "signin"
        st.rerun()


# =========================================================
# ACCOUNT SETTINGS
# =========================================================

def show_account_settings():
    st.title("⚙️ Account Settings")
    st.write(f"Logged in as: **{st.session_state.username}**")

    st.subheader("🔑 Change Password")

    old_password = st.text_input(
        "Current Password",
        type="password",
        key="settings_old_password"
    )

    new_password = st.text_input(
        "New Password",
        type="password",
        key="settings_new_password"
    )

    confirm_password = st.text_input(
        "Confirm New Password",
        type="password",
        key="settings_confirm_password"
    )

    if st.button("Update Password", key="update_password_button"):
        if not old_password or not new_password or not confirm_password:
            st.warning("Please fill all password fields.")
        elif new_password != confirm_password:
            st.error("New passwords do not match.")
        elif len(new_password) < 8:
            st.error("New password must contain at least 8 characters.")
        else:
            success = change_password(
                st.session_state.username,
                old_password,
                new_password
            )

            if success:
                st.success("Password changed successfully.")
            else:
                st.error("Current password is incorrect.")


# =========================================================
# LOAD JOB DATA
# =========================================================

@st.cache_data
def load_jobs():
    for path in ["data/jobs.csv", "jobs.csv"]:
        try:
            return pd.read_csv(path)
        except FileNotFoundError:
            continue

    return pd.DataFrame()


# =========================================================
# RESUME HISTORY PAGE
# =========================================================

def show_history_page():
    st.title("📚 Resume Upload History")

    search_history = st.text_input(
        "🔍 Search by name or resume",
        placeholder="Enter user name or resume name",
        key="history_search"
    )

    records = get_history()

    # Regular users can see only their own records.
    if st.session_state.role != "admin":
        records = [
            record for record in records
            if str(record[1]).lower() == st.session_state.username.lower()
        ]

    if search_history.strip():
        search_text = search_history.lower().strip()
        records = [
            record for record in records
            if search_text in str(record[1]).lower()
            or search_text in str(record[2]).lower()
        ]

    if not records:
        st.info("No resume history available.")
        return

    for record in records:
        (
            record_id,
            name,
            resume_name,
            upload_time,
            ats_score,
            best_job,
            match_score
        ) = record

        with st.expander(f"👤 {name} | 📄 {resume_name}"):
            st.write(f"📅 **Upload Time:** {upload_time}")
            st.write(f"🎯 **ATS Score:** {ats_score}")
            st.write(f"💼 **Best Job:** {best_job}")
            st.write(f"📊 **Match Score:** {match_score}")

            report = get_report(record_id)

            st.download_button(
                "⬇️ Download Report",
                data=report,
                file_name=f"CareerMatch_Report_{record_id}.txt",
                mime="text/plain",
                key=f"history_download_{record_id}"
            )

            can_delete = (
                st.session_state.role == "admin"
                or str(name).lower() == st.session_state.username.lower()
            )

            if can_delete:
                if st.button(
                    "🗑️ Delete Record",
                    key=f"history_delete_{record_id}"
                ):
                    delete_history(record_id)
                    st.success("Record deleted.")
                    st.rerun()


# =========================================================
# ADMIN DASHBOARD PAGE
# =========================================================

def show_admin_page():
    if st.session_state.role != "admin":
        st.error("Access denied. Only the administrator can open this page.")
        return

    st.title("📊 Admin Dashboard")

    records = get_history()

    if not records:
        st.info("No records available.")
        return

    admin_data = []

    for record in records:
        (
            record_id,
            name,
            resume_name,
            upload_time,
            ats_score,
            best_job,
            match_score
        ) = record

        admin_data.append(
            {
                "ID": record_id,
                "User Name": name,
                "Resume Name": resume_name,
                "Upload Time": upload_time,
                "ATS Score": ats_score,
                "Best Job": best_job,
                "Match Score": match_score
            }
        )

    admin_df = pd.DataFrame(admin_data)

    col1, col2 = st.columns(2)

    with col1:
        st.metric("Total Resumes", len(admin_df))

    with col2:
        st.metric("Unique Users", admin_df["User Name"].nunique())

    st.dataframe(
        admin_df,
        use_container_width=True,
        hide_index=True
    )


# =========================================================
# HOME PAGE
# =========================================================


def show_home_page(jobs):
    """Creative CareerMatch AI dashboard with cards, charts and detailed job insights."""

    def safe_float(value, default=0.0):
        try:
            return float(value)
        except (TypeError, ValueError):
            return default

    def skill_list(value):
        return [x.strip() for x in str(value or "").split(",") if x.strip()]

    def pill_html(text, tone="blue"):
        return f'<span class="skill-pill {tone}">{text}</span>'

    # -----------------------------
    # Resume upload area
    # -----------------------------
    st.markdown(
        """
        <div class="dashboard-top">
            <div>
                <div class="mini-label">AI CAREER WORKSPACE</div>
                <h1>Resume Analysis Dashboard</h1>
                <p>Turn your resume into clear career insights and practical next steps.</p>
            </div>
            <div class="dashboard-badge">✦ CareerMatch AI</div>
        </div>
        """,
        unsafe_allow_html=True
    )

    user_name = st.text_input(
        "👤 Candidate Name",
        value=st.session_state.username,
        key="candidate_name"
    )

    resume = st.file_uploader(
        "📄 Upload your resume (PDF)",
        type=["pdf"],
        help="Upload a text-based PDF resume for analysis.",
        key="resume_upload"
    )

    if resume is None:
        st.markdown(
            """
            <div class="upload-empty">
                <div class="upload-icon">📄</div>
                <h3>Start your career analysis</h3>
                <p>Upload a PDF resume to unlock skill detection, ATS scoring, job matching and learning recommendations.</p>
            </div>
            """,
            unsafe_allow_html=True
        )
        return

    if not user_name.strip():
        st.warning("Please enter the candidate name.")
        return

    with st.spinner("Reading and analysing your resume..."):
        try:
            resume_text = extract_text_from_pdf(resume)
        except Exception as error:
            st.error(f"Unable to read the PDF: {error}")
            return

    if not resume_text.strip():
        st.warning("No readable text was found in this PDF.")
        return

    detected_skills = extract_skills(resume_text)

    with st.spinner("Calculating ATS score..."):
        try:
            ats_score = calculate_ats_score(resume_text, detected_skills)
        except TypeError:
            try:
                ats_score = calculate_ats_score(resume_text)
            except Exception:
                ats_score = 0
        except Exception:
            ats_score = 0

    with st.spinner("Finding suitable job roles..."):
        try:
            recommendations = recommend_jobs(resume_text, detected_skills, top_n=5)
            recommendations = pd.DataFrame(recommendations) if not isinstance(recommendations, pd.DataFrame) else recommendations
            if not recommendations.empty and "match_percentage" in recommendations.columns:
                recommendations = recommendations.sort_values("match_percentage", ascending=False).reset_index(drop=True)
        except Exception as error:
            st.error(f"Job recommendation error: {error}")
            recommendations = pd.DataFrame()

    top_job = "No suitable job found"
    top_score = 0.0
    if not recommendations.empty:
        first_row = recommendations.iloc[0]
        top_job = str(first_row.get("job_title", "Unknown Role"))
        top_score = safe_float(first_row.get("match_percentage", 0))

    required_skills = skill_list(recommendations.iloc[0].get("skills", "")) if not recommendations.empty else []
    detected_lower = {str(x).lower() for x in detected_skills}
    matched_skills = [x for x in required_skills if x.lower() in detected_lower]
    missing_skills = [x for x in required_skills if x.lower() not in detected_lower]

    try:
        career_insights = generate_career_insights(detected_skills, recommendations)
    except Exception:
        career_insights = {
            "skill_count": len(detected_skills),
            "resume_strength": "Developing",
            "career_readiness": "Moderate",
            "skills_to_improve": missing_skills
        }

    try:
        learning_skills = recommend_learning_skills(detected_skills, missing_skills)
    except Exception:
        learning_skills = missing_skills

    # -----------------------------
    # Analytics dataset
    # -----------------------------
    analytics_rows = []
    for _, job_row in recommendations.iterrows():
        role_skills = skill_list(job_row.get("skills", ""))
        for skill in role_skills:
            analytics_rows.append({
                "Skill": skill,
                "Required": 1,
                "Matched": 1 if skill.lower() in detected_lower else 0,
                "Missing": 0 if skill.lower() in detected_lower else 1
            })

    if analytics_rows:
        analytics_df = pd.DataFrame(analytics_rows).groupby("Skill", as_index=False).sum()
        analytics_df["Proficiency"] = (
            analytics_df["Matched"] / analytics_df["Required"] * 100
        ).round(0)
        analytics_df = analytics_df.sort_values(
            ["Matched", "Required"], ascending=False
        ).head(12)
    else:
        analytics_df = pd.DataFrame()

    # -----------------------------
    # Success banner
    # -----------------------------
    st.markdown(
        f"""
        <div class="success-banner">
            <div class="success-symbol">✓</div>
            <div>
                <b>Resume analysed successfully!</b>
                <span>We detected {len(detected_skills)} skills and generated {len(recommendations)} job recommendations for you.</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    # -----------------------------
    # Top metric cards
    # -----------------------------
    st.markdown('<div class="section-heading">📌 Your Resume Snapshot</div>', unsafe_allow_html=True)
    m1, m2, m3, m4 = st.columns(4)
    metric_data = [
        ("ATS Score", f"{safe_float(ats_score):.0f}/100", "Resume compatibility", "purple"),
        ("Detected Skills", str(len(detected_skills)), "Skills found in resume", "blue"),
        ("Best Match", f"{top_score:.1f}%", "Highest job similarity", "green"),
        ("Skill Gaps", str(len(missing_skills)), "Areas to improve", "orange")
    ]
    for col, (label, value, note, tone) in zip((m1, m2, m3, m4), metric_data):
        with col:
            st.markdown(
                f'<div class="metric-card {tone}"><div class="metric-label">{label}</div><div class="metric-value">{value}</div><div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True
            )

    # -----------------------------
    # Detected skills
    # -----------------------------
    st.markdown('<div class="section-heading">🧠 Detected Skills</div>', unsafe_allow_html=True)
    if detected_skills:
        skills_html = "".join(pill_html(skill, "blue") for skill in detected_skills)
        st.markdown(f'<div class="skills-panel">{skills_html}</div>', unsafe_allow_html=True)
    else:
        st.warning("No predefined skills were detected. Try uploading a resume with a clear skills section.")

    # -----------------------------
    # Best match card
    # -----------------------------
    st.markdown('<div class="section-heading">🎯 Best Job Match</div>', unsafe_allow_html=True)
    if not recommendations.empty:
        st.markdown(
            f"""
            <div class="best-match-card">
                <div class="best-match-icon">💼</div>
                <div class="best-match-content">
                    <div class="mini-label">RECOMMENDED CAREER ROLE</div>
                    <h2>{top_job}</h2>
                    <p>This role has the highest calculated match score against your detected resume skills.</p>
                </div>
                <div class="score-ring">
                    <div class="score-number">{top_score:.0f}%</div>
                    <div class="score-caption">Match Score</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True
        )
    else:
        st.info("No suitable job recommendation was generated.")

    # -----------------------------
    # Skill gap analysis
    # -----------------------------
    st.markdown('<div class="section-heading">🔍 Skill Gap Analysis</div>', unsafe_allow_html=True)
    gap_left, gap_right = st.columns(2)

    with gap_left:
        st.markdown('<div class="panel matched-panel"><h3>✓ Matched Skills</h3>', unsafe_allow_html=True)
        if matched_skills:
            for skill in matched_skills:
                st.markdown(
                    f'<div class="skill-row"><span>{skill}</span><span class="skill-percent matched">100%</span></div><div class="skill-track"><div class="skill-fill matched-fill" style="width:100%"></div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.info("No matching skills found for the best job.")
        st.markdown('</div>', unsafe_allow_html=True)

    with gap_right:
        st.markdown('<div class="panel missing-panel"><h3>! Skills to Improve</h3>', unsafe_allow_html=True)
        if missing_skills:
            for skill in missing_skills:
                st.markdown(
                    f'<div class="skill-row"><span>{skill}</span><span class="skill-percent missing">0%</span></div><div class="skill-track"><div class="skill-fill missing-fill" style="width:8%"></div></div>',
                    unsafe_allow_html=True
                )
        else:
            st.success("No major skill gaps found for the best match.")
        st.markdown('</div>', unsafe_allow_html=True)

    # -----------------------------
    # Career insights
    # -----------------------------
    st.markdown('<div class="section-heading">💡 Career Insights</div>', unsafe_allow_html=True)
    ci1, ci2, ci3, ci4 = st.columns(4)
    insight_values = [
        ("Skills Detected", career_insights.get("skill_count", len(detected_skills)) if isinstance(career_insights, dict) else len(detected_skills), "Total unique skills", "purple"),
        ("Resume Strength", career_insights.get("resume_strength", "Developing") if isinstance(career_insights, dict) else "Developing", "Profile evaluation", "green"),
        ("Career Readiness", career_insights.get("career_readiness", "Moderate") if isinstance(career_insights, dict) else "Moderate", "Current preparation", "blue"),
        ("Focus Areas", len(missing_skills), "Skills to strengthen", "orange")
    ]
    for col, (label, value, note, tone) in zip((ci1, ci2, ci3, ci4), insight_values):
        with col:
            st.markdown(
                f'<div class="insight-card {tone}"><div class="metric-label">{label}</div><div class="insight-value">{value}</div><div class="metric-note">{note}</div></div>',
                unsafe_allow_html=True
            )

    # -----------------------------
    # Skill analytics
    # -----------------------------
    st.markdown('<div class="section-heading">📊 Skill Analytics</div>', unsafe_allow_html=True)
    if not analytics_df.empty:
        chart_col, text_col = st.columns([1.25, 1])
        with chart_col:
            chart_view = analytics_df.set_index("Skill")[["Matched", "Missing"]]
            st.bar_chart(chart_view, height=340)
        with text_col:
            st.markdown(
                """
                <div class="analytics-explanation">
                    <h3>How to read your chart</h3>
                    <p><b>Matched:</b> Skills already detected in your resume.</p>
                    <p><b>Missing:</b> Skills requested by recommended job roles but not detected.</p>
                    <p><b>Action:</b> Prioritise missing skills that appear in multiple job descriptions.</p>
                </div>
                """,
                unsafe_allow_html=True
            )
            st.dataframe(
                analytics_df[["Skill", "Required", "Matched", "Missing", "Proficiency"]],
                use_container_width=True,
                hide_index=True
            )
    else:
        st.info("Analytics will appear after the system detects skills and job requirements.")

    # -----------------------------
    # Detailed recommendations
    # -----------------------------
    st.markdown('<div class="section-heading">💼 Detailed Job Recommendations</div>', unsafe_allow_html=True)
    if recommendations.empty:
        st.info("No detailed recommendations available.")
    else:
        for rank, (_, row) in enumerate(recommendations.iterrows(), start=1):
            title = str(row.get("job_title", "Unknown Role"))
            score = safe_float(row.get("match_percentage", 0))
            role_skills = skill_list(row.get("skills", ""))
            role_matched = [x for x in role_skills if x.lower() in detected_lower]
            role_missing = [x for x in role_skills if x.lower() not in detected_lower]
            score_width = max(0, min(100, score))

            with st.expander(f"{rank}. {title}  •  {score:.1f}% match", expanded=(rank == 1)):
                left, right = st.columns([1, 2])
                with left:
                    st.markdown(
                        f'<div class="job-score-card"><div class="job-rank">#{rank}</div><div class="job-score">{score:.1f}%</div><div class="job-score-label">Match Score</div></div>',
                        unsafe_allow_html=True
                    )
                    st.progress(score_width / 100)
                with right:
                    st.markdown(f"**Role description:** {row.get('description', 'No description available.')}")
                    st.markdown("**Key skills:** " + " ".join(pill_html(x, "blue") for x in role_skills), unsafe_allow_html=True)
                    st.markdown(
                        f'<div class="job-explanation"><b>Matched:</b> {", ".join(role_matched) if role_matched else "None yet"}<br><b>To improve:</b> {", ".join(role_missing) if role_missing else "No major gaps"}</div>',
                        unsafe_allow_html=True
                    )

    # -----------------------------
    # Learning recommendations
    # -----------------------------
    st.markdown('<div class="section-heading">🎓 Recommended Learning Path</div>', unsafe_allow_html=True)
    if learning_skills:
        learn_html = "".join(
            f'<div class="learning-item"><span class="learning-number">{i}</span><span><b>{skill}</b><br><small>Recommended to improve your job compatibility</small></span></div>'
            for i, skill in enumerate(learning_skills[:10], start=1)
        )
        st.markdown(f'<div class="learning-panel">{learn_html}</div>', unsafe_allow_html=True)
    else:
        st.success("No additional learning skills are currently recommended.")

    # -----------------------------
    # Job explorer
    # -----------------------------
    st.markdown('<div class="section-heading">🔎 Explore All Job Roles</div>', unsafe_allow_html=True)
    f1, f2 = st.columns(2)
    with f1:
        roles = ["All Roles"] + sorted(jobs["job_title"].dropna().unique().tolist()) if "job_title" in jobs.columns else ["All Roles"]
        selected_role = st.selectbox("Filter by job role", roles, key="job_role_filter")
    with f2:
        search_text = st.text_input("Search job or skill", placeholder="Python, Data Analyst...", key="job_search")

    try:
        filtered_jobs = filter_jobs(jobs, selected_role, search_text)
    except Exception:
        filtered_jobs = jobs

    if not filtered_jobs.empty:
        st.dataframe(
            filtered_jobs[[x for x in ["job_title", "skills", "description"] if x in filtered_jobs.columns]],
            use_container_width=True,
            hide_index=True
        )
    else:
        st.warning("No jobs match your filters.")

    # -----------------------------
    # Download + save history
    # -----------------------------
    st.markdown('<div class="section-heading">📄 Download Your Analysis</div>', unsafe_allow_html=True)
    try:
        analysis_report = generate_analysis_report(
            ats_score=ats_score,
            detected_skills=detected_skills,
            top_job=top_job,
            top_score=top_score,
            matched_skills=matched_skills,
            missing_skills=missing_skills,
            learning_skills=learning_skills,
            career_insights=career_insights
        )
        st.download_button(
            "⬇️ Download Resume Analysis Report",
            data=analysis_report,
            file_name="CareerMatch_AI_Analysis_Report.txt",
            mime="text/plain",
            key="download_current_report"
        )

        history_key = f"{st.session_state.username}|{resume.name}|{round(safe_float(ats_score), 2)}|{round(top_score, 2)}"
        if history_key not in st.session_state.saved_history_keys:
            save_history(
                user_name=st.session_state.username,
                resume_name=resume.name,
                ats_score=ats_score,
                best_job=top_job,
                match_score=top_score,
                report=analysis_report
            )
            st.session_state.saved_history_keys.add(history_key)
            st.success("Analysis saved in your history.")
    except Exception as error:
        st.error(f"Could not generate report: {error}")


# =========================================================
# MAIN APPLICATION
# =========================================================

if not st.session_state.logged_in:
    show_auth_page()
    st.stop()


with st.sidebar:
    st.markdown(
        """
        <div class="sidebar-brand">
            <div class="sidebar-brand-icon">🤖</div>
            <div>
                <div class="sidebar-brand-title">CareerMatch AI</div>
                <div class="sidebar-brand-subtitle">SMART CAREER WORKSPACE</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True
    )

    st.markdown(
        f"""
        <div class="sidebar-user">
            <strong>👤 &nbsp;{st.session_state.username}</strong><br>
            <small>Role: {st.session_state.role.title()}</small>
        </div>
        <div class="sidebar-section-label">Main navigation</div>
        """,
        unsafe_allow_html=True
    )

    page_options = [
        "🏠 Home",
        "📚 Resume History",
        "⚙️ Account Settings"
    ]

    if st.session_state.role == "admin":
        page_options.append("📊 Admin Dashboard")

    selected_page = st.radio(
        "Navigation",
        page_options,
        key="main_navigation",
        label_visibility="collapsed"
    )

    st.markdown(
        """
        <div class="sidebar-footer">
            <b>✨ Build your next opportunity</b><br>
            Analyse your resume, discover matching roles and improve your skills step by step.
        </div>
        """,
        unsafe_allow_html=True
    )
    st.divider()

    if st.button("🚪  Logout", key="logout_button", use_container_width=True):
        st.session_state.logged_in = False
        st.session_state.username = ""
        st.session_state.role = "user"
        st.session_state.saved_history_keys = set()
        st.rerun()


if selected_page == "⚙️ Account Settings":
    show_account_settings()
    st.stop()

if selected_page == "📚 Resume History":
    show_history_page()
    st.stop()

if selected_page == "📊 Admin Dashboard":
    show_admin_page()
    st.stop()


jobs = load_jobs()

if jobs.empty:
    st.error(
        "jobs.csv was not found. Please make sure it exists inside the data folder."
    )
    st.stop()

show_home_page(jobs)

st.divider()
st.caption(
    "CareerMatch AI | AI-Based Resume & Job Recommendation System | "
    "B.Tech CSE (AI & ML)"
)
