"""
GNDTruth - Modern Chat-Style Interface
Integrated design from index.html
"""
import os
import uuid
import time
import requests
import streamlit as st
from typing import Optional

# =============================================================================
# CONFIGURATION
# =============================================================================

if os.getenv("DOCKER_COMPOSE") == "true":
    API_URL = "http://api:8000"
else:
    API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

if not API_URL.endswith("/"):
    API_URL += "/"

# Page configuration - sidebar state will be controlled dynamically
st.set_page_config(
    page_title="GNDTruth",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="auto"
)

# =============================================================================
# MODERN CSS WITH GRADIENT DESIGN
# =============================================================================

st.markdown("""
<style>
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}

    /* Import Feather Icons */
    @import url('https://unpkg.com/feather-icons/dist/feather.css');

    /* Color scheme matching index.html */
    :root {
        --gradient-start: #FE5C00;
        --gradient-mid: #000000;
        --gradient-end: #757575;
        --bg-gray: #F9FAFB;
        --white: #FFFFFF;
        --gray-50: #F9FAFB;
        --gray-100: #F3F4F6;
        --gray-200: #E5E7EB;
        --gray-300: #D1D5DB;
        --gray-400: #9CA3AF;
        --gray-500: #6B7280;
        --gray-600: #4B5563;
        --gray-700: #374151;
        --gray-800: #1F2937;
        --gray-900: #111827;
    }

    /* Gradient background */
    .gradient-bg {
        background: linear-gradient(135deg, #FE5C00 0%, #000000 50%, #757575 100%);
    }

    /* Main container */
    .main {
        background-color: var(--bg-gray);
        padding: 0;
    }

    /* Header bar - matching index.html */
    .header-bar {
        background: var(--white);
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
        padding: 0.75rem 0;
        position: fixed;
        top: 0;
        left: 0;
        right: 0;
        z-index: 1000;
    }

    .header-content {
        max-width: 1280px;
        margin: 0 auto;
        padding: 0 1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .logo-container {
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    .logo-icon {
        background: linear-gradient(135deg, #FE5C00 0%, #000000 50%, #757575 100%);
        padding: 0.5rem;
        border-radius: 0.5rem;
        display: flex;
        align-items: center;
        justify-content: center;
        width: 36px;
        height: 36px;
    }

    .logo-text {
        font-size: 1.25rem;
        font-weight: 700;
        color: var(--gray-800);
    }

    /* Auth buttons in header */
    .auth-nav {
        display: flex;
        gap: 1rem;
        align-items: center;
    }

    /* Main content area */
    .content-wrapper {
        max-width: 1280px;
        margin: 0 auto;
        padding: 6rem 1rem 2rem 1rem;
    }

    /* Hero section */
    .hero-section {
        max-width: 56rem;
        margin: 0 auto 3rem auto;
        text-align: center;
    }

    .hero-title {
        font-size: 1.875rem;
        font-weight: 700;
        color: var(--gray-600);
        margin-bottom: 0.75rem;
        letter-spacing: 0.025em;
    }

    .hero-subtitle {
        font-size: 1.125rem;
        color: var(--gray-600);
        margin: 0;
    }

    /* Chat container - matching index.html */
    .chat-container {
        background: var(--white);
        border-radius: 0.75rem;
        box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
        overflow: hidden;
        max-width: 56rem;
        margin: 0 auto;
        min-height: 500px;
        display: flex;
        flex-direction: column;
    }

    /* Chat header */
    .chat-header {
        background: var(--gray-50);
        padding: 1rem 1.5rem;
        border-bottom: 1px solid var(--gray-200);
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .chat-header-left {
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }

    .chat-header-icon {
        background: linear-gradient(135deg, #FE5C00 0%, #000000 50%, #757575 100%);
        padding: 1rem;
        border-radius: 0.75rem;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 80px;
        height: 80px;
        margin: 0 auto;
    }

    .chat-header-icon-container {
        display: flex;
        justify-content: center;
        margin: 2rem 0;
    }

    .chat-header-title {
        font-weight: 500;
        color: var(--gray-600);
        font-size: 0.95rem;
        letter-spacing: 0.025em;
    }

    .chat-header-info {
        font-size: 0.875rem;
        color: var(--gray-400);
    }

    /* Chat content area */
    .chat-content {
        flex: 1;
        padding: 2rem 1.5rem;
        display: flex;
        align-items: center;
        justify-content: center;
        min-height: 300px;
    }

    .chat-empty-state {
        text-align: center;
    }

    .chat-empty-icon {
        background: linear-gradient(135deg, #FE5C00 0%, #000000 50%, #757575 100%);
        padding: 1rem;
        border-radius: 9999px;
        display: inline-flex;
        align-items: center;
        justify-content: center;
        width: 64px;
        height: 64px;
        margin-bottom: 1rem;
    }

    .chat-empty-title {
        font-size: 1.25rem;
        font-weight: 500;
        color: var(--gray-600);
        margin-bottom: 0.5rem;
        letter-spacing: 0.05em;
    }

    .chat-empty-subtitle {
        font-size: 1rem;
        color: var(--gray-500);
        max-width: 28rem;
        margin: 0 auto;
    }

    /* Input area */
    .chat-input-container {
        border-top: 1px solid var(--gray-200);
        padding: 1rem;
        background: var(--white);
    }

    .stTextInput > div > div > input {
        border: 1px solid var(--gray-200) !important;
        border-radius: 0.5rem !important;
        padding: 1rem 1rem !important;
        font-size: 1rem !important;
        transition: all 0.2s ease !important;
        background: var(--white) !important;
        color: var(--gray-900) !important;
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1) !important;
    }

    .stTextInput > div > div > input:focus {
        border-color: #3B82F6 !important;
        box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1) !important;
        outline: none !important;
    }

    .input-disclaimer {
        text-align: center;
        margin-top: 0.5rem;
        font-size: 0.75rem;
        color: var(--gray-500);
    }

    /* Button styling */
    .stButton > button {
        background: var(--gray-900) !important;
        color: white !important;
        border: none !important;
        border-radius: 0.375rem !important;
        padding: 0.5rem 1rem !important;
        font-size: 0.875rem !important;
        font-weight: 500 !important;
        transition: all 0.2s ease !important;
        cursor: pointer !important;
    }

    .stButton > button:hover {
        background: var(--gray-700) !important;
    }

    /* Header buttons specifically */
    .header-btn-login {
        background: transparent !important;
        color: var(--gray-600) !important;
    }

    .header-btn-login:hover {
        color: var(--gray-900) !important;
        background: transparent !important;
    }

    /* Results section */
    .results-section {
        max-width: 1200px;
        margin: 2rem auto;
        padding: 0 1rem;
    }

    .metric-card {
        background: var(--white);
        border: 1px solid var(--gray-200);
        border-radius: 0.75rem;
        padding: 2rem;
        text-align: center;
        transition: all 0.2s ease;
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
    }

    .metric-card:hover {
        border-color: var(--gray-300);
        box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1);
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--gray-800);
        margin: 0;
    }

    .metric-label {
        font-size: 0.875rem;
        color: var(--gray-500);
        text-transform: uppercase;
        letter-spacing: 0.05em;
        margin-top: 0.5rem;
    }

    /* Expander styling */
    .streamlit-expanderHeader {
        background: var(--white) !important;
        border: 1px solid var(--gray-200) !important;
        border-radius: 0.5rem !important;
        font-weight: 500 !important;
    }

    /* Dashboard header styling */
    .dashboard-header {
        background: var(--white);
        box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1);
        padding: 0.75rem 0;
        margin-bottom: 1rem;
    }

    .dashboard-header-content {
        max-width: 1280px;
        margin: 0 auto;
        padding: 0 1rem;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    .status-indicator {
        display: flex;
        align-items: center;
        margin-right: 1rem;
    }

    .status-dot {
        width: 0.75rem;
        height: 0.75rem;
        border-radius: 9999px;
        background: #10B981;
        margin-right: 0.5rem;
    }

    .status-text {
        font-size: 0.875rem;
        color: var(--gray-600);
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# HEADER
# =============================================================================

def render_header():
    """Render top header with logo and auth buttons - matching index.html"""
    st.markdown("""
    <div class="header-bar">
        <div class="header-content">
            <div class="logo-container">
                <div class="logo-icon">
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="18" y1="20" x2="18" y2="10"></line>
                        <line x1="12" y1="20" x2="12" y2="4"></line>
                        <line x1="6" y1="20" x2="6" y2="14"></line>
                    </svg>
                </div>
                <span class="logo-text">GNDTruth</span>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    # Auth buttons in columns (positioned via CSS)
    _, col_login, col_signup = st.columns([6, 1, 1])
    with col_login:
        if st.button("Log in", key="header_login", use_container_width=True):
            st.session_state.show_auth = "login"
            st.rerun()
    with col_signup:
        if st.button("Sign up", key="header_signup", use_container_width=True):
            st.session_state.show_auth = "signup"
            st.rerun()

def _fetch_history(token: str) -> list:
    """Fetch the user's analysis history from the API."""
    try:
        resp = requests.get(
            f"{API_URL}me/history",
            headers={"Authorization": f"Bearer {token}"},
            timeout=10,
        )
        if resp.status_code == 200:
            return resp.json()
    except Exception:
        pass
    return []


def render_dashboard_sidebar():
    """Render sidebar for logged-in users"""
    user_info = st.session_state.user_info or {}
    user_name = user_info.get("full_name", "User")
    user_tier = user_info.get("subscription_tier", "free").title()

    # Use Streamlit's sidebar
    with st.sidebar:
        # User profile header
        st.markdown(f"""
        <div style="display: flex; align-items: center; gap: 0.75rem; padding: 1rem 0; border-bottom: 1px solid var(--gray-200);">
            <div style="background: linear-gradient(135deg, #FE5C00 0%, #000000 50%, #757575 100%); padding: 0.5rem; border-radius: 9999px; display: flex; align-items: center; justify-content: center; width: 40px; height: 40px;">
                <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2"></path>
                    <circle cx="12" cy="7" r="4"></circle>
                </svg>
            </div>
            <div>
                <div style="font-weight: 500; color: var(--gray-800); font-size: 0.95rem;">{user_name}</div>
                <div style="font-size: 0.75rem; color: var(--gray-500);">{user_tier} Plan</div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # ── Search History ───────────────────────────────────────────────
        st.markdown("""
        <div style="margin-top: 1.5rem; margin-bottom: 0.5rem;">
            <h3 style="font-size: 0.75rem; font-weight: 600; color: var(--gray-500); text-transform: uppercase; letter-spacing: 0.05em; margin-bottom: 0.5rem;">Search History</h3>
        </div>
        """, unsafe_allow_html=True)

        history = _fetch_history(st.session_state.auth_token)
        if history:
            for entry in history[:15]:  # show up to 15 recent entries
                label = entry.get("paper_title") or entry.get("paper_id", "Unknown")
                short_label = label[:38] + "…" if len(label) > 40 else label
                score = entry.get("consensus_score", 0.0)
                date = entry.get("created_at", "")[:10]
                btn_label = f"📄 {short_label}\n{date} · score {score:.2f}"
                if st.button(btn_label, key=f"hist_{entry['id']}", use_container_width=True):
                    # Pre-fill the search field with this paper ID
                    st.session_state["prefill_paper_id"] = entry.get("paper_id", "")
                    st.rerun()
        else:
            st.caption("No analyses yet — run your first search above.")

        # Spacer
        st.markdown("<div style='flex: 1; min-height: 2rem;'></div>", unsafe_allow_html=True)

        # Logout button at bottom
        st.markdown("<div style='border-top: 1px solid var(--gray-200); padding-top: 1rem; margin-top: 2rem;'></div>", unsafe_allow_html=True)

        if st.button("🚪 Log Out", key="sidebar_logout", use_container_width=True):
            st.session_state.auth_token = None
            st.session_state.user_info = None
            st.session_state.analysis_data = None
            st.rerun()

def render_dashboard_header(user_name):
    """Render header for logged-in dashboard"""
    st.markdown(f"""
    <div class="dashboard-header">
        <div class="dashboard-header-content">
            <div class="logo-container">
                <div class="logo-icon">
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <line x1="18" y1="20" x2="18" y2="10"></line>
                        <line x1="12" y1="20" x2="12" y2="4"></line>
                        <line x1="6" y1="20" x2="6" y2="14"></line>
                    </svg>
                </div>
                <span class="logo-text">GNDTruth</span>
            </div>
            <div style="display: flex; align-items: center;">
                <div class="status-indicator">
                    <div class="status-dot"></div>
                    <span class="status-text">Connected</span>
                </div>
                <div style="padding: 0.5rem; border-radius: 9999px; background: var(--gray-100); cursor: pointer;">
                    <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                        <path d="M18 8A6 6 0 0 0 6 8c0 7-3 9-3 9h18s-3-2-3-9"></path>
                        <path d="M13.73 21a2 2 0 0 1-3.46 0"></path>
                    </svg>
                </div>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# =============================================================================
# AUTHENTICATION
# =============================================================================

if "auth_token" not in st.session_state:
    st.session_state.auth_token = None
if "user_info" not in st.session_state:
    st.session_state.user_info = None
if "show_auth" not in st.session_state:
    st.session_state.show_auth = None
if "prefill_paper_id" not in st.session_state:
    st.session_state.prefill_paper_id = ""

def login_user(email: str, password: str) -> bool:
    """Login user"""
    try:
        response = requests.post(
            f"{API_URL}auth/login",
            data={"username": email, "password": password},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        if response.status_code == 200:
            data = response.json()
            st.session_state.auth_token = data["access_token"]

            user_response = requests.get(
                f"{API_URL}users/me",
                headers={"Authorization": f"Bearer {st.session_state.auth_token}"}
            )
            if user_response.status_code == 200:
                st.session_state.user_info = user_response.json()
                return True
        return False
    except:
        return False

def register_user(email: str, password: str, full_name: str) -> bool:
    """Register new user"""
    try:
        response = requests.post(
            f"{API_URL}auth/register",
            json={"email": email, "password": password, "full_name": full_name}
        )
        return response.status_code in [200, 201]
    except:
        return False

# =============================================================================
# MAIN APP
# =============================================================================

# Show auth modal if requested
if st.session_state.show_auth == "login":
    with st.container():
        st.markdown("## Login")
        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Login", use_container_width=True):
                if login_user(email, password):
                    st.success("✅ Logged in!")
                    st.session_state.show_auth = None
                    time.sleep(0.5)
                    st.rerun()
                else:
                    st.error("Invalid credentials")
        with col2:
            if st.button("Cancel", use_container_width=True):
                st.session_state.show_auth = None
                st.rerun()

elif st.session_state.show_auth == "signup":
    with st.container():
        st.markdown("## Sign Up")
        full_name = st.text_input("Full Name", key="signup_name")
        email = st.text_input("Email", key="signup_email")
        password = st.text_input("Password", type="password", key="signup_password")
        password2 = st.text_input("Confirm Password", type="password", key="signup_password2")

        col1, col2 = st.columns(2)
        with col1:
            if st.button("Create Account", use_container_width=True):
                if password != password2:
                    st.error("Passwords don't match")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters")
                elif register_user(email, password, full_name):
                    st.success("✅ Account created! Please login.")
                    st.session_state.show_auth = "login"
                    time.sleep(1)
                    st.rerun()
                else:
                    st.error("Registration failed")
        with col2:
            if st.button("Cancel", use_container_width=True):
                st.session_state.show_auth = None
                st.rerun()

else:
    # Main page - check if user is logged in
    is_logged_in = st.session_state.auth_token is not None

    if is_logged_in:
        # Dashboard view for logged-in users
        render_dashboard_sidebar()

        user_name = st.session_state.user_info.get("full_name", "User") if st.session_state.user_info else "User"
        render_dashboard_header(user_name)

        # Hero section
        #st.markdown("""
        #<div style="max-width: 56rem; margin: 3rem auto 3rem auto; text-align: center;">
        #    <h1 style="font-size: 1.875rem; font-weight: 700; color: var(--gray-600); margin-bottom: 0.75rem; letter-spacing: 0.025em;">ANALYZE ACADEMIC PAPERS</h1>
        #    <p style="font-size: 1.125rem; color: var(--gray-600); margin: 0;">through citation network analysis to determine scientific consensus</p>
        #</div>
        #""", unsafe_allow_html=True)

        # Welcome message with gradient icon
        #st.markdown(f"""
        #<div style="max-width: 64rem; margin: 0 auto 2rem auto; padding: 1.5rem; background: var(--white); border-radius: 0.75rem; box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);">
        #    <div style="display: flex; align-items: center; justify-content: space-between; padding-bottom: 1rem; border-bottom: 1px solid var(--gray-200);">
        #        <div style="display: flex; align-items: center;">
        #            <div style="background: linear-gradient(135deg, #FE5C00 0%, #000000 50%, #757575 100%); padding: 0.5rem; border-radius: 9999px; width: 36px; height: 36px; display: flex; align-items: center; justify-content: center; margin-right: 0.75rem;">
        #                <svg xmlns="http://www.w3.org/2000/svg" width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        #                    <line x1="18" y1="20" x2="18" y2="10"></line>
        #                    <line x1="12" y1="20" x2="12" y2="4"></line>
        #                    <line x1="6" y1="20" x2="6" y2="14"></line>
        #                </svg>
        #            </div>
        #            <span style="font-weight: 500; color: var(--gray-600);">ANALYZE CITATIONS</span>
        #        </div>
        #        <span style="font-size: 0.875rem; color: var(--gray-400);">Welcome back, {user_name}</span>
        #    </div>
        #    <div style="padding: 2rem; text-align: center;">
        #        <div style="background: linear-gradient(135deg, #FE5C00 0%, #000000 50%, #757575 100%); padding: 1rem; border-radius: 9999px; width: 64px; height: 64px; display: inline-flex; align-items: center; justify-content: center; margin-bottom: 1rem;">
        #            <svg xmlns="http://www.w3.org/2000/svg" width="32" height="32" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
        #                <line x1="18" y1="20" x2="18" y2="10"></line>
        #                <line x1="12" y1="20" x2="12" y2="4"></line>
        #                <line x1="6" y1="20" x2="6" y2="14"></line>
        #            </svg>
        #        </div>
        #        <h3 style="font-size: 1.25rem; font-weight: 500; color: var(--gray-600); margin-bottom: 0.5rem;">Analyze a paper</h3>
        #        <p style="color: var(--gray-500);">Paper ID (arXiv ID or DOI)</p>
        #    </div>
        #</div>
        #""", unsafe_allow_html=True)
    else:
        # Landing page for non-logged-in users
        render_header()

        st.markdown("""
        <!-- Centered Logo Icon -->
        <div class="chat-header-icon-container">
            <div class="chat-header-icon">
                <svg xmlns="http://www.w3.org/2000/svg" width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="white" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                    <line x1="18" y1="20" x2="18" y2="10"></line>
                    <line x1="12" y1="20" x2="12" y2="4"></line>
                    <line x1="6" y1="20" x2="6" y2="14"></line>
                </svg>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Hero section
        st.markdown("""
        <div class="hero-section">
            <h1 class="hero-title">ANALYZE ACADEMIC PAPERS</h1>
            <p class="hero-subtitle">through citation network analysis to determine scientific consensus</p>
        </div>
        """, unsafe_allow_html=True)

    # Input area (common for both logged-in and non-logged-in)

    # Search method toggle
    search_method = st.radio(
        "Search by:",
        ["Paper ID (arXiv/DOI)", "Paper Title"],
        horizontal=True,
        key="search_method"
    )

    if search_method == "Paper ID (arXiv/DOI)":
        prefill = st.session_state.pop("prefill_paper_id", "") or ""
        paper_id = st.text_input(
            "",
            value=prefill,
            placeholder="e.g., 1706.03762 or 10.1038/s41586-020-2649-2",
            label_visibility="collapsed",
            key="paper_input"
        )
        paper_title = None
    else:
        paper_title = st.text_input(
            "",
            placeholder="e.g., Attention is All You Need",
            label_visibility="collapsed",
            key="title_input"
        )
        paper_id = None

    # Advanced options in an expander
    with st.expander("⚙️ Advanced Options"):
        # Number of papers slider
        max_papers = st.slider(
            "Number of papers to analyze",
            min_value=10,
            max_value=50,
            value=20,
            step=5,
            help="Maximum number of citing papers to analyze"
        )

        # Temporal weighting controls
        st.markdown("---")
        st.markdown("**Temporal Weighting:**")

        favor_option = st.radio(
            "Weight bias",
            ["Favor newer research", "Favor older research", "No temporal bias"],
            index=0,
            help="Choose whether to give more weight to recent or established research"
        )

        if favor_option != "No temporal bias":
            temporal_lambda = st.slider(
                "Temporal weight strength",
                min_value=0.01,
                max_value=0.20,
                value=0.05,
                step=0.01,
                help="Higher values = stronger bias. λ=0.05 gives half-weight at ~14 years, λ=0.10 at ~7 years"
            )
            favor_newer = favor_option == "Favor newer research"
        else:
            temporal_lambda = 0.0
            favor_newer = True  # Doesn't matter when lambda is 0

        # Authorship bias controls
        st.markdown("---")
        st.markdown("**Authorship Bias:**")

        apply_authorship_bias = st.checkbox(
            "Reduce weight for self-citations",
            value=True,
            help="Citations from papers sharing authors with the original work receive reduced weight"
        )

        if apply_authorship_bias:
            authorship_penalty = st.slider(
                "Self-citation weight penalty",
                min_value=0.0,
                max_value=1.0,
                value=0.5,
                step=0.05,
                help="0.0 = ignore self-citations completely, 1.0 = no penalty"
            )
        else:
            authorship_penalty = 1.0

        # Journal metrics controls
        st.markdown("---")
        st.markdown("**Journal Quality Metrics:**")

        use_journal_metrics = st.checkbox(
            "Weight by journal quality metrics",
            value=False,
            help="Apply additional weighting based on journal impact metrics"
        )

        if use_journal_metrics:
            st.markdown("Select metrics to use:")
            col_m1, col_m2, col_m3 = st.columns(3)

            with col_m1:
                use_eigenfactor = st.checkbox("Eigenfactor Score", value=True, help="Journal influence metric")
            with col_m2:
                use_sjr = st.checkbox("SJR", value=True, help="SCImago Journal Rank")
            with col_m3:
                use_snip = st.checkbox("SNIP", value=True, help="Source Normalized Impact per Paper")

            journal_metrics = []
            if use_eigenfactor:
                journal_metrics.append("eigenfactor")
            if use_sjr:
                journal_metrics.append("sjr")
            if use_snip:
                journal_metrics.append("snip")

            invert_metrics = st.checkbox(
                "Invert metrics (favor less prominent journals)",
                value=False,
                help="Reverse the weighting to give more importance to papers from lower-impact journals"
            )
        else:
            journal_metrics = None
            invert_metrics = False

        # Category filters
        st.markdown("---")
        st.markdown("**Filter by category:**")
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            filter_support = st.checkbox("Support", value=True, key="filter_support")
        with col2:
            filter_extend = st.checkbox("Extend", value=True, key="filter_extend")
        with col3:
            filter_neutral = st.checkbox("Neutral", value=True, key="filter_neutral")
        with col4:
            filter_refute = st.checkbox("Refute", value=True, key="filter_refute")

        # If no filters selected, default to all
        if not any([filter_support, filter_extend, filter_neutral, filter_refute]):
            st.warning("⚠️ No categories selected. All categories will be included.")
            category_filters = ["support", "extend", "neutral", "refute"]
        else:
            category_filters = []
            if filter_support:
                category_filters.append("support")
            if filter_extend:
                category_filters.append("extend")
            if filter_neutral:
                category_filters.append("neutral")
            if filter_refute:
                category_filters.append("refute")

    st.markdown("""
    <p class="input-disclaimer">
        By messaging GNDTruth, you agree to our <a href="#" style="color: #3B82F6;">Terms</a> and have read our <a href="#" style="color: #3B82F6;">Privacy Policy</a>.
    </p>
    """, unsafe_allow_html=True)

    # Analyze button
    if st.button("🔍 Analyze Paper", use_container_width=False):
        if paper_id or paper_title:
            with st.spinner("Analyzing citations..."):
                try:
                    # Try without auth first (if API allows)
                    headers = {}
                    if st.session_state.auth_token:
                        headers["Authorization"] = f"Bearer {st.session_state.auth_token}"

                    # Build request payload
                    payload = {
                        "max_citations": max_papers,
                        "category_filters": category_filters,
                        "use_temporal_weighting": temporal_lambda > 0,
                        "use_temporal_distribution": True,
                        "temporal_lambda": temporal_lambda,
                        "favor_newer": favor_newer,
                        "apply_authorship_bias": apply_authorship_bias,
                        "authorship_penalty": authorship_penalty,
                        "use_journal_metrics": use_journal_metrics,
                        "journal_metrics": journal_metrics,
                        "invert_metrics": invert_metrics
                    }

                    if paper_id:
                        payload["paper_id"] = paper_id
                    else:
                        payload["paper_title"] = paper_title

                    response = requests.post(
                        f"{API_URL}analyze",
                        json=payload,
                        headers=headers if headers else None,
                        timeout=120
                    )

                    if response.status_code == 200:
                        st.session_state.analysis_data = response.json()
                        st.session_state.category_filters = category_filters
                        st.rerun()
                    elif response.status_code == 401:
                        st.error("⚠️ Please login to analyze papers")
                        st.session_state.show_auth = "login"
                        st.rerun()
                    elif response.status_code == 429:
                        error_detail = response.json().get("detail", {})
                        if isinstance(error_detail, dict):
                            used = error_detail.get("current_usage", "N/A")
                            cap = error_detail.get("limit", "N/A")
                            st.error(f"⚠️ Monthly analysis limit reached ({used} / {cap}).")
                            st.info("Contact your administrator to raise the limit (MONTHLY_ANALYSIS_LIMIT env var).")
                        else:
                            st.error("⚠️ Monthly analysis limit reached.")
                    else:
                        st.error(f"Error: {response.status_code}")
                except Exception as e:
                    st.error(f"Error: {str(e)}")
        else:
            st.warning("Please enter a paper ID or title")

    # Results section
    if "analysis_data" in st.session_state and st.session_state.analysis_data:
        data = st.session_state.analysis_data

        # Check for retraction first
        if data.get("is_retracted"):
            st.markdown('<div class="results-section">', unsafe_allow_html=True)

            # Show paper info
            if data.get("paper_title"):
                st.warning(f"📄 **{data['paper_title']}**")
                st.caption(f"Paper ID: `{data.get('paper_id', 'N/A')}`")
            elif data.get("paper_id"):
                st.warning(f"📄 Paper ID: `{data['paper_id']}`")

            # Display prominent retraction warning
            st.error(f"### ⚠️ RETRACTED PAPER")
            st.error(data.get("retraction_notice", "This paper has been retracted and should not be cited."))
            st.markdown("""
            **What does this mean?**
            - This paper has been officially withdrawn from the scientific record
            - The findings are considered unreliable and should not be used
            - No further citation analysis is performed for retracted papers
            """)
            st.markdown('</div>', unsafe_allow_html=True)

        elif data.get("items"):
            st.markdown('<div class="results-section">', unsafe_allow_html=True)

            # Metrics
            st.markdown("### Results")

            # Show which paper was analyzed (helpful when searching by title)
            if data.get("paper_title"):
                st.info(f"📄 **{data['paper_title']}**")
                st.caption(f"Paper ID: `{data.get('paper_id', 'N/A')}`")
            elif data.get("paper_id"):
                st.info(f"📄 Analyzed Paper ID: `{data['paper_id']}`")
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{data["counts"]["support"]}</div>
                    <div class="metric-label">Support</div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{data["counts"]["extend"]}</div>
                    <div class="metric-label">Extend</div>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{data["counts"]["neutral"]}</div>
                    <div class="metric-label">Neutral</div>
                </div>
                """, unsafe_allow_html=True)

            with col4:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{data["counts"]["refute"]}</div>
                    <div class="metric-label">Refute</div>
                </div>
                """, unsafe_allow_html=True)

            with col5:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{data["consensus_score"]}</div>
                    <div class="metric-label">Consensus</div>
                </div>
                """, unsafe_allow_html=True)

            # Trend Analysis Section
            if data.get("trend_analysis"):
                st.markdown("---")
                st.markdown("### Citation Trend Analysis")

                trend = data["trend_analysis"]
                trend_icons = {
                    "trending_up": "🔥",
                    "declining": "📉",
                    "stable": "➡️"
                }

                trend_colors = {
                    "trending_up": "#00cc00",
                    "declining": "#6c757d",  # Gray instead of red - declining isn't necessarily bad
                    "stable": "#ffaa00"
                }

                icon = trend_icons.get(trend["trend_direction"], "➡️")
                color = trend_colors.get(trend["trend_direction"], "#ffaa00")

                # Display trend indicator
                st.markdown(f"""
                <div style="background-color: {color}22; border-left: 4px solid {color}; padding: 15px; border-radius: 5px; margin-bottom: 20px;">
                    <h3 style="margin: 0; color: {color};">{icon} {trend["trend_direction"].replace("_", " ").title()}</h3>
                    <p style="margin: 5px 0 0 0; color: #666;">{trend["explanation"]}</p>
                    <p style="margin: 10px 0 0 0; font-size: 0.9em; color: #888;">
                        Recent (last 3 years): {trend["recent_citations_count"]} citations |
                        Historical: {trend["historical_citations_count"]} citations |
                        Momentum Score: {trend["momentum_score"]}x
                    </p>
                </div>
                """, unsafe_allow_html=True)

                # Create citation timeline scatter plot with separate dots per category
                if data.get("items"):
                    import pandas as pd
                    import plotly.graph_objects as go

                    # Collect all citations with year and category
                    citation_data = []
                    category_map = {
                        "support": "Support",
                        "extend": "Extend",
                        "neutral": "Neutral",
                        "refute": "Refute"
                    }

                    for item in data["items"]:
                        year = item.get("year")
                        polarity = item.get("polarity", "neutral")
                        if year:
                            citation_data.append({
                                "year": year,
                                "category": category_map.get(polarity, "Neutral")
                            })

                    if citation_data:
                        df = pd.DataFrame(citation_data)

                        # Create scatter plot with one trace per category
                        fig = go.Figure()

                        colors = {
                            "Support": "#28a745",
                            "Extend": "#007bff",
                            "Neutral": "#6c757d",
                            "Refute": "#dc3545"
                        }

                        for category in ["Support", "Extend", "Neutral", "Refute"]:
                            category_df = df[df["category"] == category]
                            if not category_df.empty:
                                # Count citations per year for this category
                                year_counts = category_df.groupby("year").size().reset_index(name="count")

                                fig.add_trace(go.Scatter(
                                    x=year_counts["year"],
                                    y=year_counts["count"],
                                    mode="markers",
                                    name=category,
                                    marker=dict(
                                        size=10,
                                        color=colors[category],
                                        line=dict(width=1, color="white")
                                    )
                                ))

                        fig.update_layout(
                            title="Citations Over Time by Category",
                            xaxis_title="Year",
                            yaxis_title="Number of Citations",
                            height=400,
                            hovermode="closest",
                            xaxis=dict(type="linear", dtick=1),  # Force whole number years
                            yaxis=dict(dtick=1)  # Force whole number counts
                        )

                        st.plotly_chart(fig, use_container_width=True)

            # Citations organized by category
            st.markdown("---")
            st.markdown("### Citations by Category")

            # Group items by polarity
            categorized_items = {
                "support": [],
                "extend": [],
                "neutral": [],
                "refute": []
            }

            for item in data["items"]:
                polarity = item.get("polarity", "neutral").lower()
                if polarity in categorized_items:
                    categorized_items[polarity].append(item)

            # Display each category
            category_labels = {
                "support": "📗 Supporting Papers",
                "extend": "📘 Extending Papers",
                "neutral": "📄 Neutral Papers",
                "refute": "📕 Refuting Papers"
            }

            for category, label in category_labels.items():
                items = categorized_items[category]
                if items:
                    with st.expander(f"{label} ({len(items)})", expanded=(category == "support")):
                        for item in items:
                            st.markdown(f"**{item.get('title', 'Citation')}**")
                            st.markdown(f"*Classification:* {item['polarity'].title()} (Confidence: {item['confidence']:.2f})")
                            if item.get('year'):
                                st.markdown(f"*Year:* {item['year']}")
                            st.markdown(f"*Explanation:* {item['explanation']}")
                            st.markdown(f"> {item['snippet']}")
                            st.markdown("---")

            st.markdown('</div>', unsafe_allow_html=True)
