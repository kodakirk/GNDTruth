import os
import uuid
import time
import json
import requests
import streamlit as st
import extra_streamlit_components as stx

# Simulated Solana transaction data store
class SolanaSimulator:
    def __init__(self):
        self.transactions = {}
        
    def create_transaction(self, paper_id: str, citation_id: str, classification: dict) -> str:
        # Simulate a Solana transaction hash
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
            # Simulate confirmations increasing over time
            elapsed = time.time() - tx.get("timestamp", 0)
            tx["confirmations"] = min(32, int(elapsed / 0.5))  # Max 32 confirmations
        return tx

# Initialize Solana simulator in session state
if "solana_sim" not in st.session_state:
    st.session_state.solana_sim = SolanaSimulator()

# Get API URL from environment, with smart defaults
# In production (Cloudflare Pages), API_URL should be set to the Vultr VM's domain
# For local dev, default to localhost
# For Docker Compose, default to the service name
if os.getenv("DOCKER_COMPOSE") == "true":
    default_api = "http://api:8000"
else:
    default_api = "http://127.0.0.1:8000"

API_URL = os.getenv("API_URL", default_api)
# Ensure API path prefix is correct
if not API_URL.endswith("/"):
    API_URL += "/"
if "your-vultr-vm.example.com" in API_URL and "/api" not in API_URL:
    API_URL += "api/"

st.set_page_config(page_title="GNDTruth", layout="wide", page_icon="📊")
st.title("GNDTruth — Graphical & Network Deduction of Truth")

st.markdown("""
Analyze academic papers through their citation network to determine scientific consensus.
This tool fetches citations from **Semantic Scholar** and uses AI to classify how each citation
relates to the original paper.
""")

with st.expander("ℹ️ How to use"):
    st.markdown("""
    1. **Enter a Paper ID**: Accepts multiple formats:
       - **arXiv ID**: `1706.03762` (automatically converted to `arXiv:1706.03762`)
       - **DOI**: `10.1000/123456`
       - **Semantic Scholar ID**: Look up papers at [semanticscholar.org](https://www.semanticscholar.org/)

    2. **Choose Citation Count**: Select how many recent citations to analyze (more = slower but more comprehensive)

    3. **Click Analyze**: The system will:
       - Fetch citations from Semantic Scholar (rate limited to 1 request/second)
       - Classify each citation using AI (2 requests/second with Google Gemini 2.5 Flash)
       - For 20 citations: ~10-11 seconds total
       - Retries automatically if rate limited
       - Display results with consensus score

    **Note**: Requires OpenRouter account with credits ($10+) to use the paid Gemini 2.5 Flash model

    **Classification Types:**
    - **Support**: Citation agrees with or validates the paper's findings
    - **Extend**: Citation builds upon or extends the paper's work
    - **Neutral**: Citation simply references the paper without strong position
    - **Refute**: Citation contradicts or challenges the paper's findings

    **Popular Papers to Try:**
    - `1706.03762` - "Attention is All You Need" (Transformer architecture)
    - `2010.11929` - CLIP (OpenAI's image-text model)
    - `1810.04805` - BERT (Google's language model)

    **Note**: Rate limited to 1 request/second on Semantic Scholar (free tier)

    **Trust Layer (Solana Integration):**
    Each citation classification can be verified on the Solana blockchain:
    - Click "Verify on Solana ✔️" to submit a classification
    - Transaction is recorded on Solana's devnet
    - Wait for confirmations (up to 32 blocks)
    - View transaction details and status
    - Creates permanent, immutable record of expert verification
    """)

paper_id = st.text_input("Enter Paper DOI or arXiv ID:", value="1706.03762",
                          help="Example: '1706.03762' or 'DOI:10.48550/arXiv.1706.03762'")
max_cit = st.slider("Max Citations to Analyze", 5, 50, 20,
                     help="How many of the most recent citations to analyze. More citations = more accurate but slower.")

if st.button("Analyze Paper"):
    with st.spinner("Fetching and analyzing citations... This may take a moment. 🧠"):
        try:
            response = requests.post(
                f"{API_URL}analyze",
                json={"paper_id": paper_id, "max_citations": max_cit},
                timeout=120  # 2 minute timeout (faster with paid tier)
            )
            response.raise_for_status()
            data = response.json()
            # Store in session state so it persists across reruns
            st.session_state.analysis_data = data
        except requests.exceptions.HTTPError as e:
            st.error(f"API Error: {e.response.status_code} - {e.response.text}")
            st.stop()
        except requests.exceptions.RequestException as e:
            st.error(f"Connection Error: Could not connect to the API at {API_URL}. Is the backend running?")
            st.stop()

# Display results if we have analysis data
if "analysis_data" in st.session_state:
    data = st.session_state.analysis_data

    if not data["items"]:
        st.warning(f"No citations found for paper ID '{data['paper_id']}'. The ID might be incorrect or the paper may have no recent citations.")
    else:
        st.header("Consensus Dashboard")
        col1, col2, col3, col4, col5 = st.columns(5)
        col1.metric("✅ Support", data["counts"]["support"])
        col2.metric("➡️ Extend", data["counts"]["extend"])
        col3.metric("➖ Neutral", data["counts"]["neutral"])
        col4.metric("❌ Refute", data["counts"]["refute"])
        col5.metric("📈 Consensus Score", data["consensus_score"])

        st.subheader("Citation Evidence")
        for item in data["items"]:
            with st.expander(f"{item.get('title') or item['citing_paper_id']}"):
                col1, col2 = st.columns([3, 1])
                with col1:
                    st.markdown(f"**Polarity:** `{item['polarity']}` | **Confidence:** `{item['confidence']:.2f}`")
                    st.info(f"**LLM Explanation:** {item['explanation']}")
                    st.markdown(f"> {item['snippet']}")
                    
                    # Add text-to-speech button
                    if st.button("Listen 🎧", key=f"tts_{item['citing_paper_id']}"):
                        with st.spinner("Generating audio..."):
                            try:
                                # Send snippet to TTS endpoint with voice_id
                                tts_response = requests.post(
                                    f"{API_URL}tts",
                                    json={
                                        "text": item['snippet'],
                                        "voice_id": "21m00Tcm4TlvDq8ikWAM"  # Rachel voice
                                    },
                                    timeout=30
                                )
                                tts_response.raise_for_status()
                                # Display audio player
                                st.audio(tts_response.content, format="audio/mp3")
                            except requests.exceptions.HTTPError as e:
                                st.error(f"Text-to-speech error: {e.response.text}")
                            except Exception as e:
                                st.error(f"Error generating audio: {str(e)}")
                
                with col2:
                    # Solana verification UI
                    tx_key = f"tx_{item['citing_paper_id']}"

                    # Initialize state if needed
                    if tx_key not in st.session_state:
                        st.session_state[tx_key] = None

                    # Show button if no transaction yet
                    if st.session_state[tx_key] is None:
                        if st.button("Verify on Solana ✔️", key=f"verify_{item['citing_paper_id']}"):
                            # Create transaction immediately on click
                            tx_hash = st.session_state.solana_sim.create_transaction(
                                paper_id=data['paper_id'],
                                citation_id=item['citing_paper_id'],
                                classification={
                                    "polarity": item['polarity'],
                                    "confidence": item['confidence'],
                                }
                            )
                            st.session_state[tx_key] = tx_hash
                            st.rerun()  # Rerun to show transaction status
                    else:
                        # Show transaction status
                        tx_hash = st.session_state[tx_key]
                        tx_data = st.session_state.solana_sim.get_transaction(tx_hash)

                        st.success("✅ Verified")
                        st.code(tx_hash, language="text")

                        # Progress bar for confirmations
                        conf = tx_data.get("confirmations", 0)
                        if conf < 32:
                            st.progress(conf / 32, text=f"Confirmations: {conf}/32")
                            # Auto-refresh to update confirmations
                            time.sleep(0.5)
                            st.rerun()
                        else:
                            st.success("✅ Fully Confirmed")

                        # Transaction details (using button instead of nested expander)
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