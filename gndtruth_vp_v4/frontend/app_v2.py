"""
GNDTruth Frontend - Production Version with Authentication
Modern UI with Stripe Integration
"""
import os
import uuid
import time
import json
import requests
import streamlit as st
from typing import Optional

# =============================================================================
# CONFIGURATION
# =============================================================================

# API URL configuration
if os.getenv("DOCKER_COMPOSE") == "true":
    API_URL = "http://api:8000"
else:
    API_URL = os.getenv("API_URL", "http://127.0.0.1:8000")

if not API_URL.endswith("/"):
    API_URL += "/"

# Page configuration
st.set_page_config(
    page_title="GNDTruth - Citation Network Analysis",
    layout="wide",
    page_icon="📊",
    initial_sidebar_state="expanded"
)

# =============================================================================
# CUSTOM CSS FOR MODERN DESIGN
# =============================================================================

st.markdown("""
<style>
    /* Main theme colors */
    :root {
        --primary-color: #4F46E5;
        --secondary-color: #10B981;
        --background-color: #F9FAFB;
        --card-background: #FFFFFF;
        --text-primary: #111827;
        --text-secondary: #6B7280;
        --border-color: #E5E7EB;
        --success-color: #10B981;
        --warning-color: #F59E0B;
        --error-color: #EF4444;
    }

    /* Global styles */
    .main {
        background-color: var(--background-color);
    }

    /* Header styling */
    .main-header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 2rem;
        border-radius: 12px;
        margin-bottom: 2rem;
        color: white;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    }

    .main-header h1 {
        margin: 0;
        font-size: 2.5rem;
        font-weight: 700;
    }

    .main-header p {
        margin: 0.5rem 0 0 0;
        font-size: 1.1rem;
        opacity: 0.9;
    }

    /* Card styling */
    .metric-card {
        background: var(--card-background);
        padding: 1.5rem;
        border-radius: 12px;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.05);
        border: 1px solid var(--border-color);
        margin-bottom: 1rem;
        transition: transform 0.2s, box-shadow 0.2s;
    }

    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 12px rgba(0, 0, 0, 0.1);
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 700;
        color: var(--primary-color);
    }

    .metric-label {
        font-size: 0.9rem;
        color: var(--text-secondary);
        text-transform: uppercase;
        letter-spacing: 0.05em;
    }

    /* Tier badge */
    .tier-badge {
        display: inline-block;
        padding: 0.375rem 0.75rem;
        border-radius: 9999px;
        font-size: 0.875rem;
        font-weight: 600;
        margin-left: 0.5rem;
    }

    .tier-free {
        background-color: #E5E7EB;
        color: #374151;
    }

    .tier-pro {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
    }

    .tier-enterprise {
        background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
        color: white;
    }

    /* Button styling */
    .stButton > button {
        border-radius: 8px;
        padding: 0.5rem 2rem;
        font-weight: 600;
        transition: all 0.2s;
    }

    .stButton > button:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.3);
    }

    /* Progress bar */
    .usage-progress {
        width: 100%;
        height: 8px;
        background-color: #E5E7EB;
        border-radius: 4px;
        overflow: hidden;
        margin-top: 0.5rem;
    }

    .usage-progress-bar {
        height: 100%;
        background: linear-gradient(90deg, #667eea 0%, #764ba2 100%);
        transition: width 0.3s ease;
    }

    /* Citation card */
    .citation-card {
        background: white;
        border: 1px solid var(--border-color);
        border-radius: 12px;
        padding: 1.5rem;
        margin-bottom: 1rem;
        transition: all 0.2s;
    }

    .citation-card:hover {
        border-color: var(--primary-color);
        box-shadow: 0 4px 12px rgba(79, 70, 229, 0.1);
    }

    /* Auth forms */
    .auth-container {
        max-width: 400px;
        margin: 2rem auto;
        padding: 2rem;
        background: white;
        border-radius: 12px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.1);
    }

    /* Pricing cards */
    .pricing-card {
        background: white;
        border: 2px solid var(--border-color);
        border-radius: 16px;
        padding: 2rem;
        text-align: center;
        transition: all 0.3s;
        height: 100%;
    }

    .pricing-card:hover {
        transform: translateY(-8px);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.15);
        border-color: var(--primary-color);
    }

    .pricing-card.featured {
        border-color: var(--primary-color);
        border-width: 3px;
        transform: scale(1.05);
    }

    .pricing-price {
        font-size: 3rem;
        font-weight: 700;
        color: var(--primary-color);
        margin: 1rem 0;
    }

    .pricing-feature {
        padding: 0.5rem 0;
        color: var(--text-primary);
    }
</style>
""", unsafe_allow_html=True)

# =============================================================================
# SOLANA SIMULATOR
# =============================================================================

class SolanaSimulator:
    def __init__(self):
        self.transactions = {}

    def create_transaction(self, paper_id: str, citation_id: str, classification: dict) -> str:
        tx_hash = f"5{uuid.uuid4().hex[:8]}...{uuid.uuid4().hex[:4]}"
        self.transactions[tx_hash] = {
            "paper_id": paper_id,
            "citation_id": citation_id,
            "classification": classification,
            "timestamp": time.time(),
            "confirmations": 0
        }
        return tx_hash

    def get_transaction(self, tx_hash: str) -> dict:
        tx = self.transactions.get(tx_hash, {})
        if tx:
            elapsed = time.time() - tx.get("timestamp", 0)
            tx["confirmations"] = min(32, int(elapsed / 0.5))
        return tx

# Initialize session state
if "solana_sim" not in st.session_state:
    st.session_state.solana_sim = SolanaSimulator()

if "auth_token" not in st.session_state:
    st.session_state.auth_token = None

if "user_info" not in st.session_state:
    st.session_state.user_info = None

if "current_page" not in st.session_state:
    st.session_state.current_page = "home"

# =============================================================================
# AUTHENTICATION FUNCTIONS
# =============================================================================

def login_user(email: str, password: str) -> bool:
    """Login user and store auth token."""
    try:
        response = requests.post(
            f"{API_URL}auth/login",
            data={"username": email, "password": password},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )

        if response.status_code == 200:
            data = response.json()
            st.session_state.auth_token = data["access_token"]

            # Fetch user info
            user_response = requests.get(
                f"{API_URL}users/me",
                headers={"Authorization": f"Bearer {st.session_state.auth_token}"}
            )

            if user_response.status_code == 200:
                st.session_state.user_info = user_response.json()
                return True

        return False

    except Exception as e:
        st.error(f"Login error: {str(e)}")
        return False


def register_user(email: str, password: str, full_name: str) -> bool:
    """Register a new user."""
    try:
        response = requests.post(
            f"{API_URL}auth/register",
            json={
                "email": email,
                "password": password,
                "full_name": full_name
            }
        )

        if response.status_code in [200, 201]:
            return True
        else:
            st.error(f"Registration failed: {response.text}")
            return False

    except Exception as e:
        st.error(f"Registration error: {str(e)}")
        return False


def logout_user():
    """Logout user and clear session."""
    st.session_state.auth_token = None
    st.session_state.user_info = None
    st.session_state.current_page = "home"


def get_usage_stats() -> Optional[dict]:
    """Get user usage statistics."""
    if not st.session_state.auth_token:
        return None

    try:
        response = requests.get(
            f"{API_URL}me/usage",
            headers={"Authorization": f"Bearer {st.session_state.auth_token}"}
        )

        if response.status_code == 200:
            return response.json()
        return None

    except:
        return None


def get_analysis_history() -> list:
    """Get user analysis history."""
    if not st.session_state.auth_token:
        return []

    try:
        response = requests.get(
            f"{API_URL}me/history?limit=50",
            headers={"Authorization": f"Bearer {st.session_state.auth_token}"}
        )

        if response.status_code == 200:
            return response.json()
        return []

    except:
        return []


def create_checkout_session(tier: str) -> Optional[str]:
    """Create Stripe checkout session."""
    if not st.session_state.auth_token:
        return None

    try:
        response = requests.post(
            f"{API_URL}stripe/create-checkout-session",
            json={"tier": tier},
            headers={"Authorization": f"Bearer {st.session_state.auth_token}"}
        )

        if response.status_code == 200:
            return response.json()["checkout_url"]
        else:
            st.error(f"Checkout error: {response.json().get('detail', 'Unknown error')}")
            return None

    except Exception as e:
        st.error(f"Checkout error: {str(e)}")
        return None


# =============================================================================
# SIDEBAR
# =============================================================================

def render_sidebar():
    """Render sidebar with user info and navigation."""
    with st.sidebar:
        st.markdown("### GNDTruth")

        if st.session_state.auth_token:
            # User info
            user = st.session_state.user_info
            if user:
                st.markdown(f"**{user.get('full_name', 'User')}**")
                st.markdown(f"📧 {user.get('email', '')}")

                # Subscription tier badge
                tier = user.get('subscription_tier', 'free').upper()
                tier_class = f"tier-{user.get('subscription_tier', 'free').lower()}"
                st.markdown(
                    f'<span class="tier-badge {tier_class}">{tier}</span>',
                    unsafe_allow_html=True
                )

                st.markdown("---")

                # Usage stats
                usage = get_usage_stats()
                if usage:
                    st.markdown("#### Usage This Month")
                    current = usage['current_month_analyses']
                    limit = usage['limit']
                    remaining = usage['remaining']

                    # Progress bar
                    percentage = (current / limit * 100) if limit > 0 else 0
                    st.markdown(f"""
                    <div style="margin-bottom: 1rem;">
                        <div style="display: flex; justify-content: space-between; margin-bottom: 0.5rem;">
                            <span style="font-size: 1.5rem; font-weight: 700;">{current}</span>
                            <span style="font-size: 0.9rem; color: #6B7280;">/ {limit}</span>
                        </div>
                        <div class="usage-progress">
                            <div class="usage-progress-bar" style="width: {min(percentage, 100)}%"></div>
                        </div>
                        <div style="margin-top: 0.5rem; font-size: 0.875rem; color: #6B7280;">
                            {remaining} analyses remaining
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

                    if remaining < 3 and tier == "FREE":
                        st.warning("⚠️ Almost at limit! Consider upgrading.")
                        if st.button("⬆️ Upgrade Now", key="sidebar_upgrade"):
                            st.session_state.current_page = "pricing"
                            st.rerun()

                st.markdown("---")

            # Navigation
            st.markdown("#### Navigation")

            if st.button("🏠 Home", use_container_width=True):
                st.session_state.current_page = "home"
                st.rerun()

            if st.button("📊 Analysis History", use_container_width=True):
                st.session_state.current_page = "history"
                st.rerun()

            if st.button("💳 Pricing & Upgrade", use_container_width=True):
                st.session_state.current_page = "pricing"
                st.rerun()

            st.markdown("---")

            if st.button("🚪 Logout", use_container_width=True):
                logout_user()
                st.rerun()

        else:
            # Not logged in
            st.info("Please login to continue")

            if st.button("🔐 Login", use_container_width=True):
                st.session_state.current_page = "login"
                st.rerun()

            if st.button("✨ Sign Up", use_container_width=True):
                st.session_state.current_page = "signup"
                st.rerun()

            st.markdown("---")
            st.markdown("#### About")
            st.markdown("""
            GNDTruth analyzes academic papers through citation network analysis
            to determine scientific consensus.
            """)


# =============================================================================
# AUTH PAGES
# =============================================================================

def render_login_page():
    """Render login page."""
    st.markdown('<div class="main-header"><h1>🔐 Login</h1><p>Welcome back to GNDTruth</p></div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown('<div class="auth-container">', unsafe_allow_html=True)

        email = st.text_input("Email", key="login_email")
        password = st.text_input("Password", type="password", key="login_password")

        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            if st.button("Login", use_container_width=True, type="primary"):
                if email and password:
                    with st.spinner("Logging in..."):
                        if login_user(email, password):
                            st.success("✅ Logged in successfully!")
                            time.sleep(0.5)
                            st.session_state.current_page = "home"
                            st.rerun()
                        else:
                            st.error("Invalid email or password")
                else:
                    st.warning("Please enter email and password")

        with col_btn2:
            if st.button("Sign Up Instead", use_container_width=True):
                st.session_state.current_page = "signup"
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)


def render_signup_page():
    """Render signup page."""
    st.markdown('<div class="main-header"><h1>✨ Sign Up</h1><p>Join GNDTruth today</p></div>', unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])

    with col2:
        st.markdown('<div class="auth-container">', unsafe_allow_html=True)

        full_name = st.text_input("Full Name", key="signup_name")
        email = st.text_input("Email", key="signup_email")
        password = st.text_input("Password", type="password", key="signup_password")
        password2 = st.text_input("Confirm Password", type="password", key="signup_password2")

        col_btn1, col_btn2 = st.columns(2)

        with col_btn1:
            if st.button("Create Account", use_container_width=True, type="primary"):
                if not all([full_name, email, password, password2]):
                    st.warning("Please fill all fields")
                elif password != password2:
                    st.error("Passwords don't match")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters")
                else:
                    with st.spinner("Creating account..."):
                        if register_user(email, password, full_name):
                            st.success("✅ Account created! Please login.")
                            time.sleep(1)
                            st.session_state.current_page = "login"
                            st.rerun()

        with col_btn2:
            if st.button("Login Instead", use_container_width=True):
                st.session_state.current_page = "login"
                st.rerun()

        st.markdown('</div>', unsafe_allow_html=True)


# =============================================================================
# MAIN CONTENT PAGES
# =============================================================================

def render_home_page():
    """Render home page with paper analysis."""
    st.markdown('<div class="main-header"><h1>📊 GNDTruth</h1><p>Graphical & Network Deduction of Truth</p></div>', unsafe_allow_html=True)

    # Analysis form
    st.markdown("### Analyze a Paper")

    col1, col2 = st.columns([3, 1])

    with col1:
        paper_id = st.text_input(
            "Paper ID (arXiv ID or DOI)",
            value="1706.03762",
            help="Example: '1706.03762' or 'DOI:10.48550/arXiv.1706.03762'"
        )

    with col2:
        max_cit = st.slider("Max Citations", 5, 50, 20, help="More citations = more accurate but slower")

    if st.button("🔍 Analyze Paper", type="primary", use_container_width=True):
        if not st.session_state.auth_token:
            st.error("⚠️ Please login to analyze papers")
            if st.button("Go to Login"):
                st.session_state.current_page = "login"
                st.rerun()
        else:
            with st.spinner("Analyzing citations... This may take a moment. 🧠"):
                try:
                    response = requests.post(
                        f"{API_URL}analyze",
                        json={"paper_id": paper_id, "max_citations": max_cit},
                        headers={"Authorization": f"Bearer {st.session_state.auth_token}"},
                        timeout=120
                    )

                    if response.status_code == 200:
                        data = response.json()
                        st.session_state.analysis_data = data
                    elif response.status_code == 429:
                        # Usage limit reached
                        error_data = response.json()
                        st.error(f"⚠️ {error_data['detail']['message']}")
                        st.info(error_data['detail']['upgrade_info'])
                        if st.button("⬆️ View Pricing"):
                            st.session_state.current_page = "pricing"
                            st.rerun()
                        st.stop()
                    else:
                        st.error(f"API Error: {response.status_code} - {response.text}")
                        st.stop()

                except requests.exceptions.Timeout:
                    st.error("Request timed out. Please try again with fewer citations.")
                    st.stop()
                except Exception as e:
                    st.error(f"Error: {str(e)}")
                    st.stop()

    # Display results
    if "analysis_data" in st.session_state:
        data = st.session_state.analysis_data

        if not data["items"]:
            st.warning(f"No citations found for paper ID '{data['paper_id']}'")
        else:
            st.markdown("---")
            st.markdown("### Consensus Dashboard")

            # Metrics
            col1, col2, col3, col4, col5 = st.columns(5)

            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value" style="color: #10B981;">{data["counts"]["support"]}</div>
                    <div class="metric-label">✅ Support</div>
                </div>
                """, unsafe_allow_html=True)

            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value" style="color: #3B82F6;">{data["counts"]["extend"]}</div>
                    <div class="metric-label">➡️ Extend</div>
                </div>
                """, unsafe_allow_html=True)

            with col3:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value" style="color: #6B7280;">{data["counts"]["neutral"]}</div>
                    <div class="metric-label">➖ Neutral</div>
                </div>
                """, unsafe_allow_html=True)

            with col4:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value" style="color: #EF4444;">{data["counts"]["refute"]}</div>
                    <div class="metric-label">❌ Refute</div>
                </div>
                """, unsafe_allow_html=True)

            with col5:
                st.markdown(f"""
                <div class="metric-card">
                    <div class="metric-value">{data["consensus_score"]}</div>
                    <div class="metric-label">📈 Consensus</div>
                </div>
                """, unsafe_allow_html=True)

            st.markdown("---")
            st.markdown("### Citation Evidence")

            # Citations
            for item in data["items"]:
                with st.expander(f"{item.get('title') or item['citing_paper_id']}"):
                    col1, col2 = st.columns([3, 1])

                    with col1:
                        st.markdown(f"**Polarity:** `{item['polarity']}` | **Confidence:** `{item['confidence']:.2f}`")
                        st.info(f"**LLM Explanation:** {item['explanation']}")
                        st.markdown(f"> {item['snippet']}")

                        # TTS button
                        if st.button("🎧 Listen", key=f"tts_{item['citing_paper_id']}"):
                            with st.spinner("Generating audio..."):
                                try:
                                    tts_response = requests.post(
                                        f"{API_URL}tts",
                                        json={"text": item['snippet'], "voice_id": "21m00Tcm4TlvDq8ikWAM"},
                                        timeout=30
                                    )
                                    tts_response.raise_for_status()
                                    st.audio(tts_response.content, format="audio/mp3")
                                except Exception as e:
                                    st.error(f"TTS error: {str(e)}")

                    with col2:
                        # Solana verification
                        tx_key = f"tx_{item['citing_paper_id']}"

                        if tx_key not in st.session_state:
                            st.session_state[tx_key] = None

                        if st.session_state[tx_key] is None:
                            if st.button("✔️ Verify on Solana", key=f"verify_{item['citing_paper_id']}"):
                                tx_hash = st.session_state.solana_sim.create_transaction(
                                    paper_id=data['paper_id'],
                                    citation_id=item['citing_paper_id'],
                                    classification={"polarity": item['polarity'], "confidence": item['confidence']}
                                )
                                st.session_state[tx_key] = tx_hash
                                st.rerun()
                        else:
                            tx_hash = st.session_state[tx_key]
                            tx_data = st.session_state.solana_sim.get_transaction(tx_hash)

                            st.success("✅ Verified")
                            st.code(tx_hash, language="text")

                            conf = tx_data.get("confirmations", 0)
                            if conf < 32:
                                st.progress(conf / 32, text=f"Confirmations: {conf}/32")
                                time.sleep(0.5)
                                st.rerun()
                            else:
                                st.success("✅ Fully Confirmed")

                            if st.button("📊 Details", key=f"details_{item['citing_paper_id']}"):
                                st.json({
                                    "network": "Solana Devnet (Simulated)",
                                    "program": "GNDTruth Citations v1",
                                    "slot": 245000000 + int(time.time() % 1000000),
                                    "confirmations": conf,
                                    "note": "This is a simulated transaction for demo purposes",
                                    "data": {
                                        "paper_id": tx_data["paper_id"],
                                        "citation_id": tx_data["citation_id"],
                                        "classification": tx_data["classification"]
                                    }
                                })


def render_history_page():
    """Render analysis history page."""
    st.markdown('<div class="main-header"><h1>📊 Analysis History</h1><p>Your past paper analyses</p></div>', unsafe_allow_html=True)

    history = get_analysis_history()

    if not history:
        st.info("No analysis history yet. Analyze a paper to get started!")
        if st.button("🔍 Analyze a Paper"):
            st.session_state.current_page = "home"
            st.rerun()
    else:
        st.markdown(f"**Total Analyses:** {len(history)}")
        st.markdown("---")

        for analysis in history:
            with st.expander(f"📄 {analysis['paper_id']} - {analysis['created_at'][:10]}"):
                col1, col2, col3, col4, col5 = st.columns(5)

                with col1:
                    st.metric("Citations Analyzed", analysis['citations_analyzed'])

                with col2:
                    st.metric("✅ Support", analysis['support_count'])

                with col3:
                    st.metric("➡️ Extend", analysis['extend_count'])

                with col4:
                    st.metric("➖ Neutral", analysis['neutral_count'])

                with col5:
                    st.metric("📈 Consensus", f"{analysis['consensus_score']:.3f}")

                st.markdown(f"**Analyzed:** {analysis['created_at']}")


def render_pricing_page():
    """Render pricing page with Stripe checkout."""
    st.markdown('<div class="main-header"><h1>💳 Pricing</h1><p>Choose the plan that works for you</p></div>', unsafe_allow_html=True)

    # Get current tier
    current_tier = "free"
    if st.session_state.user_info:
        current_tier = st.session_state.user_info.get('subscription_tier', 'free').lower()

    col1, col2, col3 = st.columns(3)

    # Free tier
    with col1:
        st.markdown("""
        <div class="pricing-card">
            <h3>Free</h3>
            <div class="pricing-price">$0<span style="font-size: 1rem;">/mo</span></div>
            <div class="pricing-feature">✅ 10 analyses/month</div>
            <div class="pricing-feature">📊 Citation analysis</div>
            <div class="pricing-feature">🎯 Consensus scoring</div>
            <div class="pricing-feature">🎧 TTS narration</div>
            <div class="pricing-feature">⛓️ Solana verification</div>
        </div>
        """, unsafe_allow_html=True)

        if current_tier == "free":
            st.success("✅ Current Plan")
        else:
            st.info("Available after cancellation")

    # Pro tier
    with col2:
        st.markdown("""
        <div class="pricing-card featured">
            <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 0.5rem; border-radius: 8px; margin-bottom: 1rem; font-weight: 600;">MOST POPULAR</div>
            <h3>Pro</h3>
            <div class="pricing-price">$29<span style="font-size: 1rem;">/mo</span></div>
            <div class="pricing-feature">✅ 100 analyses/month</div>
            <div class="pricing-feature">📜 Analysis history</div>
            <div class="pricing-feature">📥 Export CSV/PDF</div>
            <div class="pricing-feature">🔑 API access</div>
            <div class="pricing-feature">💬 Priority support</div>
        </div>
        """, unsafe_allow_html=True)

        if current_tier == "pro":
            st.success("✅ Current Plan")
        elif current_tier == "free":
            if st.button("⬆️ Upgrade to Pro", use_container_width=True, type="primary"):
                with st.spinner("Creating checkout session..."):
                    checkout_url = create_checkout_session("pro")
                    if checkout_url:
                        st.markdown(f"[🔗 Continue to Payment]({checkout_url})")
        else:
            st.info("Downgrade via portal")

    # Enterprise tier
    with col3:
        st.markdown("""
        <div class="pricing-card">
            <h3>Enterprise</h3>
            <div class="pricing-price">$299<span style="font-size: 1rem;">/mo</span></div>
            <div class="pricing-feature">✅ Unlimited analyses</div>
            <div class="pricing-feature">👥 Team collaboration</div>
            <div class="pricing-feature">🔧 Custom integrations</div>
            <div class="pricing-feature">📊 Advanced analytics</div>
            <div class="pricing-feature">🎯 SLA guarantee</div>
        </div>
        """, unsafe_allow_html=True)

        if current_tier == "enterprise":
            st.success("✅ Current Plan")
        elif current_tier in ["free", "pro"]:
            if st.button("⬆️ Upgrade to Enterprise", use_container_width=True):
                with st.spinner("Creating checkout session..."):
                    checkout_url = create_checkout_session("enterprise")
                    if checkout_url:
                        st.markdown(f"[🔗 Continue to Payment]({checkout_url})")

    # Manage subscription
    if current_tier in ["pro", "enterprise"]:
        st.markdown("---")
        st.markdown("### Manage Subscription")
        st.markdown("Use the Stripe Customer Portal to update payment methods, view invoices, or cancel your subscription.")

        if st.button("🔧 Manage via Stripe Portal"):
            try:
                response = requests.post(
                    f"{API_URL}stripe/create-portal-session",
                    headers={"Authorization": f"Bearer {st.session_state.auth_token}"}
                )

                if response.status_code == 200:
                    portal_url = response.json()["portal_url"]
                    st.markdown(f"[🔗 Open Customer Portal]({portal_url})")
                else:
                    st.error("Error creating portal session")
            except Exception as e:
                st.error(f"Error: {str(e)}")


# =============================================================================
# MAIN APP
# =============================================================================

def main():
    """Main app entry point."""
    render_sidebar()

    # Handle payment status
    query_params = st.query_params
    if "payment" in query_params:
        if query_params["payment"] == "success":
            st.success("✅ Payment successful! Your subscription has been activated.")
        elif query_params["payment"] == "cancelled":
            st.warning("⚠️ Payment cancelled. You can try again anytime.")

    # Route to pages
    page = st.session_state.current_page

    if page == "login":
        render_login_page()
    elif page == "signup":
        render_signup_page()
    elif page == "home":
        if st.session_state.auth_token:
            render_home_page()
        else:
            render_login_page()
    elif page == "history":
        if st.session_state.auth_token:
            render_history_page()
        else:
            st.warning("Please login to view history")
            render_login_page()
    elif page == "pricing":
        render_pricing_page()
    else:
        render_home_page()


if __name__ == "__main__":
    main()
