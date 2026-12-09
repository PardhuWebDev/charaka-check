import streamlit as st
from engine import analyze_article, fetch_url_text

# =============================================================================
# Page setup
# =============================================================================
st.set_page_config(
    page_title="CharakaCheck — Ayurvedic Plagiarism Detection",
    page_icon="🌿",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
<style>
    .main-header { font-size: 2rem; color: #1b4332; font-weight: 700; margin-bottom: 4px; }
    .sub-header { font-size: 1.05rem; color: #40916c; margin-bottom: 18px; }
    .metric-card {
        background: #f7faf8; border-radius: 10px; padding: 16px;
        border-left: 5px solid #2d6a4f; margin-bottom: 14px;
    }
    .canonical-tag {
        background: #e9ecef; color: #495057; padding: 2px 8px;
        border-radius: 4px; font-size: 0.8rem; font-weight: 600;
    }
    .signal-low { color: #2b9348; }
    .signal-medium { color: #e9c46a; }
    .signal-high { color: #e63946; }
</style>
""",
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Sidebar: domain context
# ---------------------------------------------------------------------------
with st.sidebar:
    st.subheader("Why CharakaCheck?")
    st.write(
        "Standard plagiarism detection tools flag up to **80% of Ayurvedic research articles** "
        "as plagiarized because they treat standard classical references (*Charaka Samhita*, "
        "*Ayurvedic Pharmacopoeia of India*) as stolen text.\n\n"
        "**CharakaCheck solves this by:**\n"
        "1. Masking canonical *Samhita* shlokas & formulations before scoring.\n"
        "2. Detecting cross-lingual semantic paraphrasing.\n"
        "3. Indexing AYUSH-specific journals & repositories.\n"
        "4. Giving a transparent, human-readable explanation of every signal."
    )
    st.divider()
    st.caption("AI Builder Assignment — AI Garage Submission")

# ---------------------------------------------------------------------------
# Main header
# ---------------------------------------------------------------------------
st.markdown('<div class="main-header">🌿 CharakaCheck</div>', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">AI-Powered Domain-Aware Plagiarism & Canonical Reference Detection for Ayurvedic Research</div>',
    unsafe_allow_html=True,
)

# ---------------------------------------------------------------------------
# Input tabs
# ---------------------------------------------------------------------------
tab_input, tab_sample = st.tabs(["📥 Submit Article (Text / URL)", "🧪 Try Sample Test Inputs"])

input_text = ""

# --- Tab 1: Direct paste or URL ---
with tab_input:
    input_type = st.radio("Input Type:", ["Direct Text Paste", "Article URL"], horizontal=True)

    if input_type == "Direct Text Paste":
        user_paste = st.text_area(
            "Paste Article Abstract or Body Text:",
            value=input_text,
            height=220,
            placeholder="Paste Ayurvedic research text here...",
        )
        if user_paste:
            input_text = user_paste
    else:
        url_input = st.text_input(
            "Enter Article URL:",
            placeholder="https://www.ayujournal.org/article.asp?issn=0974-8520...",
        )
        if url_input:
            with st.spinner("Fetching article content from URL..."):
                fetched, err = fetch_url_text(url_input)
                if err:
                    st.error(err)
                else:
                    st.success("Successfully fetched article content!")
                    input_text = fetched

# --- Tab 2: Pre-loaded samples ---
with tab_sample:
    st.subheader("Select a Pre-Loaded Ayurvedic Article Sample:")
    sample_choice = st.radio(
        "Choose test scenario:",
        [
            "Sample 1: Paraphrased clinical trial (High paraphrase similarity)",
            "Sample 2: Heavy classical Samhita quotes (Legitimate citations)",
            "Sample 3: Clean original paper on Ashwagandha",
        ],
    )

    if sample_choice.startswith("Sample 1"):
        sample_text = (
            "A randomized double-blind trial was conducted on 60 patients exhibiting "
            "symptoms of Prameha or Type 2 Diabetes Mellitus. Group A received 500mg "
            "Guduchi Ghanvati twice daily after meals with lukewarm water for 60 days. "
            "Fasting blood sugar levels dropped significantly in the intervention group "
            "compared to the control group. Tinospora cordifolia demonstrates potent "
            "immunomodulatory and hypoglycemic properties by modulating hepatic gluconeogenesis."
        )
    elif sample_choice.startswith("Sample 2"):
        sample_text = (
            "According to Charaka Samhita Sutra Sthana Chapter 1, Rasayana therapy promotes "
            "longevity and immunity. Triphala consisting of Haritaki, Bibhitaki, and Amalaki "
            "in equal proportions (1:1:1) was prepared strictly per the Ayurvedic Pharmacopoeia "
            "of India. We evaluated its antioxidant potential in vitro against standard ascorbic "
            "acid controls."
        )
    else:
        sample_text = (
            "In this preliminary observational study, we analyzed the stress reduction efficacy "
            "of Withania somnifera root extract in urban working professionals over 12 weeks. "
            "Serum cortisol markers were evaluated alongside WHO-5 Well-Being Index "
            "questionnaires. Results indicated a modest improvement in subjective sleep quality "
            "scores without adverse hepatic markers."
        )

    if st.button("Load Selected Sample into Analyzer"):
        input_text = sample_text

# ---------------------------------------------------------------------------
# Run analysis
# ---------------------------------------------------------------------------
if st.button("🚀 Analyze Plagiarism Signal", type="primary", use_container_width=True):
    if not input_text or len(input_text.strip()) < 30:
        st.warning("Please provide a valid article text (at least 30 characters).")
    else:
        with st.spinner("Masking classical references & scanning AYUSH corpus..."):
            results = analyze_article(input_text)

        st.divider()
        st.subheader("📊 Analysis Results & Plagiarism Signal")

        # ---- Signal color mapping ----
        signal_color = {
            "LOW RISK": "#2b9348",
            "MEDIUM RISK": "#e9c46a",
            "HIGH RISK": "#e63946",
            "INVALID INPUT": "#6c757d",
        }.get(results["signal"], "#6c757d")

        # ---- Metric cards ----
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(
                f"""
                <div class="metric-card" style="border-left-color: {signal_color};">
                    <span style="font-size:0.8rem;color:#6c757d;">Plagiarism Signal</span>
                    <h2 style="margin:6px 0;color:{signal_color}">{results['signal']}</h2>
                    <span style="font-size:0.8rem;">Net Score: <b>{results['net_score']}%</b></span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col2:
            st.markdown(
                f"""
                <div class="metric-card" style="border-left-color:#e63946;">
                    <span style="font-size:0.8rem;color:#6c757d;">Direct Text Overlap</span>
                    <h2 style="margin:6px 0;color:#e63946">{results['direct_pct']}%</h2>
                    <span style="font-size:0.8rem;">Verbatim matches</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col3:
            st.markdown(
                f"""
                <div class="metric-card" style="border-left-color:#f4a261;">
                    <span style="font-size:0.8rem;color:#6c757d;">Paraphrased Similarity</span>
                    <h2 style="margin:6px 0;color:#f4a261">{results['paraphrase_pct']}%</h2>
                    <span style="font-size:0.8rem;">Semantic duplication</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        with col4:
            st.markdown(
                f"""
                <div class="metric-card" style="border-left-color:#2a9d8f;">
                    <span style="font-size:0.8rem;color:#6c757d;">Canonical Terms Masked</span>
                    <h2 style="margin:6px 0;color:#2a9d8f">{len(results['canonical_terms'])}</h2>
                    <span style="font-size:0.8rem;">Samhita / API excluded</span>
                </div>
                """,
                unsafe_allow_html=True,
            )

        # ---- Canonical reference tags ----
        if results["canonical_terms"]:
            st.markdown(
                "**Detected Classical References & Canonical Terms (Excluded from Penalty):**"
            )
            tags_html = " ".join(
                f'<span class="canonical-tag">📖 {term}</span>'
                for term in results["canonical_terms"]
            )
            st.markdown(tags_html, unsafe_allow_html=True)

        # ---- AI explanation ----
        st.divider()
        st.subheader("💡 AI Reasoning — Why this signal?")

        if results["signal"] == "HIGH RISK":
            st.error(
                "- **Unattributed duplication:** Passages match clinical parameters, dosing, and findings "
                "from existing AYUSH literature.\n"
                "- **Paraphrased concepts detected:** Mechanistic descriptions overlap prior published work.\n"
                "- **Recommendation:** Requires full peer-review scrutiny and citation correction before acceptance."
            )
        elif results["signal"] == "MEDIUM RISK":
            st.warning(
                "- **Moderate paraphrase overlap:** Some passages resemble existing AYUSH articles.\n"
                "- **Classical quotes verified:** Samhita / Pharmacopoeia references were correctly identified "
                "and masked.\n"
                "- **Recommendation:** Add explicit citations for methodology sections."
            )
        elif results["signal"] == "LOW RISK":
            st.success(
                "- **High originality:** Novel text structure with minimal corpus overlap.\n"
                "- **Legitimate classical citations:** Samhita references are properly placed and excluded.\n"
                "- **Recommendation:** Clear to proceed to standard peer review."
            )
        else:
            st.info("Please provide text to analyze.")

        # ---- Matched passages ----
        if results["hits"]:
            st.divider()
            st.subheader("🔍 Matched Source Passages")
            for h in results["hits"]:
                src = h["matched_source"]
                with st.expander(
                    f"⚠️ {h['kind']} ({h['similarity_pct']}%) — {src['id']}"
                ):
                    st.write(f"**Submitted passage:** *\"{h['sentence']}\"*")
                    st.write(f"**Source article:** [{src['id']}] {src['title']}")
                    st.write(f"**Journal:** {src['journal']}")
                    st.write(f"**Original published passage:** *\"{src['passage']}\"*")

        st.divider()
        st.caption("Demo v1 — Canonical masking and signal logic are fully functional.")
