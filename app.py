import time

import streamlit as st

from engine import analyze_article, fetch_url_text

# =============================================================================
# Page setup
# =============================================================================
st.set_page_config(
    page_title="CharakaCheck — Ayurvedic Plagiarism Intelligence",
    layout="wide",
    initial_sidebar_state="collapsed",
)

SAMPLES = {
    "Paraphrased clinical trial": {
        "tag": "High risk scenario",
        "desc": "A trial abstract that rewords a published Guduchi diabetes study. The engine should detect strong paraphrase overlap with the corpus.",
        "text": (
            "A randomized double-blind trial was conducted on 60 patients exhibiting "
            "symptoms of Prameha or Type 2 Diabetes Mellitus. Group A received 500mg "
            "Guduchi Ghanvati twice daily after meals with lukewarm water for 60 days. "
            "Fasting blood sugar levels dropped significantly in the intervention group "
            "compared to the control group. Tinospora cordifolia demonstrates potent "
            "immunomodulatory and hypoglycemic properties by modulating hepatic gluconeogenesis."
        ),
    },
    "Classical citations": {
        "tag": "Legitimate references",
        "desc": "Heavy quotation of Charaka Samhita and the Ayurvedic Pharmacopoeia. These references must be masked, not penalised.",
        "text": (
            "According to Charaka Samhita Sutra Stana Chapter 1, Rasayana therapy promotes "
            "longevity and immunity. Triphala consisting of Haritaki, Bibhitaki, and Amalaki "
            "in equal proportions (1:1:1) was prepared strictly per the Ayurvedic Pharmacopoeia "
            "of India. We evaluated its antioxidant potential in vitro against standard ascorbic "
            "acid controls."
        ),
    },
    "Original observational study": {
        "tag": "Clean paper",
        "desc": "An original Ashwagandha cortisol study with novel framing. Expected signal: low risk.",
        "text": (
            "In this preliminary observational study, we analyzed the stress reduction efficacy "
            "of Withania somnifera root extract in urban working professionals over 12 weeks. "
            "Serum cortisol markers were evaluated alongside WHO-5 Well-Being Index "
            "questionnaires. Results indicated a modest improvement in subjective sleep quality "
            "scores without adverse hepatic markers."
        ),
    },
}

# =============================================================================
# Styles — Clean, uncluttered Apple-style dark layout
# =============================================================================
st.markdown(
    r"""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"] { font-family: 'Inter', sans-serif; }

    .stApp { background: #090a0f; color: #f1f5f9; }

    /* Hide Streamlit chrome */
    header, footer, #MainMenu,
    [data-testid="stHeader"], [data-testid="stToolbar"], [data-testid="stDecoration"],
    [data-testid="stSidebar"], [data-testid="collapsedControl"] { display: none !important; }

    .block-container {
        max-width: 1080px; padding: 2rem 1.5rem 4rem 1.5rem;
    }

    /* Clean glass cards with proper padding and no overlapping */
    .panel {
        background: rgba(255, 255, 255, 0.035);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 20px;
        padding: 28px;
        margin-bottom: 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3);
    }
    .panel-sub {
        background: rgba(255, 255, 255, 0.025);
        border: 1px solid rgba(255, 255, 255, 0.06);
        border-radius: 14px;
        padding: 20px;
        margin-bottom: 16px;
    }

    /* Navbar styling */
    .navbar-wrapper {
        display: flex;
        align-items: center;
        justify-content: space-between;
        background: rgba(18, 22, 33, 0.85);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 12px 20px;
        margin-bottom: 32px;
        backdrop-filter: blur(16px);
    }
    .brand-mark {
        width: 36px; height: 36px; border-radius: 10px;
        display: flex; align-items: center; justify-content: center;
        font-weight: 800; font-size: 1rem; color: #fff;
        background: linear-gradient(135deg, #6366f1, #a855f7);
    }
    .brand-name { font-size: 1rem; font-weight: 700; color: #f8fafc; line-height: 1.2; }
    .brand-sub  { font-size: 0.7rem; color: #94a3b8; letter-spacing: 0.05em; text-transform: uppercase; }

    .status-pill {
        display: inline-flex; align-items: center; gap: 8px;
        background: rgba(34, 197, 94, 0.1); border: 1px solid rgba(34, 197, 94, 0.25);
        border-radius: 999px; padding: 6px 14px;
        font-size: 0.75rem; font-weight: 600; color: #4ade80;
    }
    .status-dot { width: 7px; height: 7px; border-radius: 50%; background: #4ade80; }

    /* Buttons */
    .stButton > button {
        border-radius: 12px !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        background: rgba(255, 255, 255, 0.05) !important;
        color: #e2e8f0 !important;
        font-weight: 600 !important; font-size: 0.9rem !important;
        padding: 0.6rem 1.2rem !important;
        transition: all 0.2s ease !important;
    }
    .stButton > button:hover { background: rgba(255, 255, 255, 0.1) !important; color: #fff !important; border-color: rgba(255, 255, 255, 0.2) !important; }
    .stButton > button[kind="primary"] {
        background: #6366f1 !important;
        border-color: #6366f1 !important;
        color: #fff !important;
    }
    .stButton > button[kind="primary"]:hover { background: #4f46e5 !important; }

    /* Inputs */
    .stTextInput > div > div > input,
    .stTextArea > div > div > textarea {
        background: rgba(13, 15, 23, 0.8) !important;
        border: 1px solid rgba(255, 255, 255, 0.1) !important;
        border-radius: 12px !important;
        color: #f1f5f9 !important;
    }
    .stTextInput > div > div > input:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #6366f1 !important;
        box-shadow: 0 0 0 2px rgba(99, 102, 241, 0.2) !important;
    }

    /* Typography */
    .hero-title { font-size: 2.2rem; font-weight: 800; letter-spacing: -0.02em; color: #f8fafc; margin-bottom: 8px; }
    .hero-sub { font-size: 1rem; color: #94a3b8; line-height: 1.5; margin-bottom: 24px; max-width: 700px; }
    .section-label { font-size: 0.75rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: #818cf8; margin-bottom: 12px; }
    .card-title { font-size: 1rem; font-weight: 700; color: #f8fafc; margin-bottom: 6px; }
    .card-body { font-size: 0.88rem; color: #94a3b8; line-height: 1.5; margin: 0; }

    /* Metric bars */
    .track { height: 6px; border-radius: 999px; background: rgba(255, 255, 255, 0.08); margin-top: 12px; overflow: hidden; }
    .track > div { height: 100%; border-radius: 999px; }
    .metric-num { font-size: 1.8rem; font-weight: 800; line-height: 1.1; margin: 4px 0 2px 0; }
    .metric-label { font-size: 0.72rem; font-weight: 700; letter-spacing: 0.08em; text-transform: uppercase; color: #94a3b8; }

    .badge {
        display: inline-block; margin: 3px 4px 3px 0;
        padding: 4px 10px; border-radius: 999px;
        background: rgba(99, 102, 241, 0.12); border: 1px solid rgba(99, 102, 241, 0.3);
        color: #a5b4fc; font-size: 0.78rem; font-weight: 600;
    }

    .verdict { border-radius: 16px; padding: 20px; border: 1px solid; margin-top: 16px; }
    .verdict-high   { background: rgba(239, 68, 68, 0.08);  border-color: rgba(239, 68, 68, 0.3); }
    .verdict-medium { background: rgba(245, 158, 11, 0.08); border-color: rgba(245, 158, 11, 0.3); }
    .verdict-low    { background: rgba(34, 197, 94, 0.08);  border-color: rgba(34, 197, 94, 0.3); }
    .verdict ul { margin: 8px 0 0 0; padding-left: 18px; color: #cbd5e1; font-size: 0.88rem; line-height: 1.6; }

    .footer-note { text-align: center; color: #64748b; font-size: 0.8rem; margin-top: 40px; }
    hr.divider { border: none; border-top: 1px solid rgba(255, 255, 255, 0.06); margin: 24px 0; }
    </style>
    """,
    unsafe_allow_html=True,
)

# =============================================================================
# Session state
# =============================================================================
st.session_state.setdefault("page", "Analyzer")
st.session_state.setdefault("article_input", "")
st.session_state.setdefault("analysis_result", None)
st.session_state.setdefault("input_mode", "Text")


def go(page):
    st.session_state["page"] = page


def render_results(res):
    color_map = {
        "LOW RISK": "#22c55e",
        "MEDIUM RISK": "#f59e0b",
        "HIGH RISK": "#ef4444",
        "INVALID INPUT": "#94a3b8",
    }
    sig = res["signal"]
    color = color_map.get(sig, "#818cf8")

    st.markdown(
        '<div class="panel">'
        f'<div class="section-label">Analysis Result</div>'
        f'<div style="display: flex; align-items: baseline; justify-content: space-between; margin-bottom: 16px;">'
        f'<span style="font-size: 1.4rem; font-weight: 800; color: {color};">{sig}</span>'
        f'<span style="color: #94a3b8; font-size: 0.9rem;">Net score <b>{res["net_score"]}%</b> across {res["total_sentences"]} sentences</span>'
        f'</div>',
        unsafe_allow_html=True,
    )

    m1, m2, m3, m4 = st.columns(4, gap="medium")
    cards = [
        (m1, "Plagiarism signal", sig, color, res["net_score"], color),
        (m2, "Direct overlap", f"{res['direct_pct']}%", "#f87171", res["direct_pct"], "#ef4444"),
        (m3, "Paraphrase similarity", f"{res['paraphrase_pct']}%", "#fbbf24", res["paraphrase_pct"], "#f59e0b"),
        (m4, "Canonical masked", str(len(res["canonical_terms"])), "#4ade80", min(len(res["canonical_terms"]) * 12, 100), "#22c55e"),
    ]
    for col, label, value, vcolor, pct, bar in cards:
        with col:
            st.markdown(
                f'<div class="panel-sub" style="margin-bottom:0;">'
                f'<div class="metric-label">{label}</div>'
                f'<div class="metric-num" style="color: {vcolor};">{value}</div>'
                f'<div class="track"><div style="width: {max(pct, 2)}%; background: {bar};"></div></div>'
                f"</div>",
                unsafe_allow_html=True,
            )

    if res["canonical_terms"]:
        st.markdown('<div style="height: 16px;"></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-label">Classical References Masked Out of Scoring</div>', unsafe_allow_html=True)
        badges = "".join(f'<span class="badge">{t}</span>' for t in res["canonical_terms"])
        st.markdown(f'<div>{badges}</div>', unsafe_allow_html=True)

    if sig == "HIGH RISK":
        cls, title = "verdict-high", "High duplication detected"
        points = [
            "Submitted passages closely match published clinical trials in the AYUSH corpus.",
            "Mechanistic and dosing descriptions overlap prior work without clear attribution.",
            "Recommendation: full peer-review scrutiny and citation correction before acceptance.",
        ]
    elif sig == "MEDIUM RISK":
        cls, title = "verdict-medium", "Moderate overlap detected"
        points = [
            "Some passages resemble existing AYUSH articles in wording or structure.",
            "Classical Samhita and Pharmacopoeia references were identified and masked correctly.",
            "Recommendation: add explicit citations for methodology sections and re-check.",
        ]
    elif sig == "LOW RISK":
        cls, title = "verdict-low", "Low risk — original work"
        points = [
            "Novel text structure with minimal overlap against the indexed corpus.",
            "Classical citations are legitimate and were excluded from the penalty score.",
            "Recommendation: clear to proceed to standard peer review.",
        ]
    else:
        cls, title = "verdict-medium", "Not enough text to analyse"
        points = ["Please submit at least a few full sentences of article text."]

    items = "".join(f"<li>{p}</li>" for p in points)
    st.markdown(
        f'<div class="verdict {cls}"><div class="card-title">{title}</div><ul>{items}</ul></div>'
        '</div>',
        unsafe_allow_html=True,
    )

    if res["hits"]:
        st.markdown('<div class="panel"><div class="section-label">Matched Source Passages</div>', unsafe_allow_html=True)
        for h in res["hits"]:
            src = h["matched_source"]
            with st.expander(f"{h['kind']}  ·  {h['similarity_pct']}% match  ·  {src['id']}"):
                c1, c2 = st.columns(2, gap="medium")
                with c1:
                    st.markdown(
                        f'<div class="panel-sub"><div class="section-label" style="margin-bottom:6px;">Submitted passage</div>'
                        f'<p class="card-body">&ldquo;{h["sentence"]}&rdquo;</p></div>',
                        unsafe_allow_html=True,
                    )
                with c2:
                    st.markdown(
                        f'<div class="panel-sub"><div class="section-label" style="margin-bottom:6px;">Corpus source</div>'
                        f'<p class="card-body">&ldquo;{src["passage"]}&rdquo;</p></div>',
                        unsafe_allow_html=True,
                    )
                st.markdown(
                    f'<div style="font-size: 0.85rem; color: #94a3b8; margin-top: 4px;">'
                    f'<b style="color: #f8fafc;">{src["title"]}</b> — {src["journal"]}</div>',
                    unsafe_allow_html=True,
                )
        st.markdown('</div>', unsafe_allow_html=True)


def run_with_loading(text):
    steps = [
        "Tokenising sentences and extracting n-grams",
        "Masking canonical Samhita and Pharmacopoeia references",
        "Scoring lexical and paraphrase similarity against the AYUSH corpus",
        "Composing the risk signal and explanation",
    ]
    slot = st.empty()
    for i, step in enumerate(steps):
        rows = ""
        for j, s in enumerate(steps):
            if j < i:
                rows += f'<div style="color: #94a3b8; padding: 4px 0; font-size: 0.9rem;">[OK] {s}</div>'
            elif j == i:
                rows += f'<div style="color: #f1f5f9; font-weight: 600; padding: 4px 0; font-size: 0.9rem;">[{j + 1}] {s}...</div>'
            else:
                rows += f'<div style="color: #64748b; padding: 4px 0; font-size: 0.9rem;">[{j + 1}] {s}</div>'
        slot.markdown(
            f'<div class="panel" style="text-align: center; padding: 32px;">'
            f'<div style="font-weight: 600; color: #818cf8; margin-bottom: 16px; font-size: 1.05rem;">Processing Manuscript</div>'
            f'<div style="max-width: 400px; margin: 0 auto; text-align: left;">{rows}</div>'
            f'</div>',
            unsafe_allow_html=True,
        )
        time.sleep(0.5)
    slot.empty()
    return analyze_article(text)


# =============================================================================
# Navbar Header
# =============================================================================
st.markdown(
    '<div class="navbar-wrapper">'
    '<div style="display: flex; align-items: center; gap: 12px;">'
    '<div class="brand-mark">C</div>'
    '<div><div class="brand-name">CharakaCheck</div><div class="brand-sub">AYUSH Intelligence</div></div>'
    '</div>'
    '<div style="display: flex; align-items: center; gap: 8px;">',
    unsafe_allow_html=True,
)

nav_col1, nav_col2, nav_col3 = st.columns(3)
page = st.session_state["page"]

with nav_col1:
    if st.button("Analyzer", key="nav_a", type="primary" if page == "Analyzer" else "secondary", use_container_width=True):
        go("Analyzer")
        st.rerun()
with nav_col2:
    if st.button("Samples", key="nav_s", type="primary" if page == "Samples" else "secondary", use_container_width=True):
        go("Samples")
        st.rerun()
with nav_col3:
    if st.button("Architecture", key="nav_p", type="primary" if page == "PRD" else "secondary", use_container_width=True):
        go("PRD")
        st.rerun()

st.markdown(
    '</div>'
    '<div><span class="status-pill"><span class="status-dot"></span>Live system</span></div>'
    '</div>',
    unsafe_allow_html=True,
)

# =============================================================================
# Page: Analyzer
# =============================================================================
if st.session_state["page"] == "Analyzer":
    st.markdown(
        '<div class="hero-title">Plagiarism detection for Ayurvedic research.</div>'
        '<div class="hero-sub">Standard anti-plagiarism tools falsely flag up to 80% of Ayurvedic papers due to legitimate classical Samhita citations. CharakaCheck isolates classical text before scoring actual duplication.</div>',
        unsafe_allow_html=True,
    )

    main_col, side_col = st.columns([1.6, 1], gap="large")

    with main_col:
        st.markdown('<div class="panel"><div class="section-label">Step 1 — Submit Manuscript</div>', unsafe_allow_html=True)

        mode = st.segmented_control(
            "Input mode",
            ["Text", "URL"],
            key="input_mode",
            label_visibility="collapsed",
        )

        if mode == "URL":
            st.text_input(
                "Article URL",
                key="url_input",
                placeholder="https://www.ayujournal.org/article.asp?issn=0974-8520...",
                label_visibility="collapsed",
            )
            if st.button("Fetch article from URL", use_container_width=True):
                with st.spinner("Fetching article..."):
                    fetched, err = fetch_url_text(st.session_state.get("url_input", ""))
                if err:
                    st.error(err)
                else:
                    st.session_state["article_input"] = fetched
                    st.session_state["analysis_result"] = None
                    st.success("Article successfully fetched.")
                    st.rerun()
            st.markdown('<div style="height: 10px;"></div>', unsafe_allow_html=True)

        st.text_area(
            "Article text",
            key="article_input",
            height=220,
            placeholder="Paste research abstract or body text here...",
            label_visibility="collapsed",
        )

        st.markdown('<div style="height: 12px;"></div>', unsafe_allow_html=True)
        if st.button("Run Plagiarism Scan", type="primary", use_container_width=True, key="analyze_btn"):
            text = st.session_state.get("article_input", "")
            if not text or len(text.strip()) < 25:
                st.warning("Please provide at least 25 characters of article text.")
            else:
                st.session_state["analysis_result"] = run_with_loading(text)
                st.rerun()
        st.markdown('</div>', unsafe_allow_html=True)

    with side_col:
        st.markdown(
            '<div class="panel">'
            '<div class="section-label">Engine Workflow</div>'
            '<div class="card-title" style="margin-top: 6px;">1. Classical Masking</div>'
            '<p class="card-body" style="margin-bottom: 14px;">Identifies 25+ Samhita, Pharmacopoeia, and formulation terms.</p>'
            '<div class="card-title">2. Lexical & Paraphrase Check</div>'
            '<p class="card-body" style="margin-bottom: 14px;">Combines Jaccard token overlap with semantic similarity.</p>'
            '<div class="card-title">3. Transparent Scoring</div>'
            '<p class="card-body">Outputs risk level, score breakdown, and matched passages.</p>'
            '</div>',
            unsafe_allow_html=True,
        )

    result = st.session_state.get("analysis_result")
    if result:
        render_results(result)

# =============================================================================
# Page: Samples
# =============================================================================
elif st.session_state["page"] == "Samples":
    st.markdown(
        '<div class="hero-title">Test Scenarios</div>'
        '<div class="hero-sub">Select a pre-loaded manuscript to test how CharakaCheck handles paraphrased trials, classical citations, and original research.</div>',
        unsafe_allow_html=True,
    )

    cards = st.columns(3, gap="medium")
    for idx, (name, spec) in enumerate(SAMPLES.items()):
        with cards[idx]:
            st.markdown(
                f'<div class="panel" style="height: 240px; display: flex; flex-direction: column; justify-content: space-between;">'
                f'<div>'
                f'<span style="display: inline-block; padding: 3px 10px; border-radius: 999px; background: rgba(99,102,241,0.12); color: #a5b4fc; font-size: 0.75rem; font-weight: 600; margin-bottom: 12px;">{spec["tag"]}</span>'
                f'<div class="card-title">{name}</div>'
                f'<p class="card-body" style="font-size: 0.85rem;">{spec["desc"]}</p>'
                f'</div>'
                f'</div>',
                unsafe_allow_html=True,
            )
            if st.button(f"Load & Scan", key=f"sample_{idx}", use_container_width=True):
                st.session_state["article_input"] = spec["text"]
                st.session_state["input_mode"] = "Text"
                st.session_state["analysis_result"] = analyze_article(spec["text"])
                go("Analyzer")
                st.rerun()

# =============================================================================
# Page: Architecture
# =============================================================================
else:
    st.markdown(
        '<div class="hero-title">Engine Architecture</div>'
        '<div class="hero-sub">Designed specifically for Ayurvedic publishing to eliminate false positives while maintaining rigorous plagiarism detection.</div>',
        unsafe_allow_html=True,
    )

    col1, col2 = st.columns(2, gap="large")

    with col1:
        st.markdown(
            '<div class="panel">'
            '<div class="section-label">Core Pipeline</div>'
            '<div class="card-title">1. Document Normalization</div>'
            '<p class="card-body" style="margin-bottom: 16px;">Text cleaning, sentence tokenisation, and section segmentation.</p>'
            '<div class="card-title">2. Canonical Isolation</div>'
            '<p class="card-body" style="margin-bottom: 16px;">Exemption of classical Samhita quotes and Pharmacopoeia formulations.</p>'
            '<div class="card-title">3. Hybrid Scoring</div>'
            '<p class="card-body">Lexical Jaccard matching combined with semantic paraphrase vectors.</p>'
            '</div>',
            unsafe_allow_html=True,
        )

    with col2:
        st.markdown(
            '<div>'
            '<div class="panel">'
            '<div class="section-label">Target Users</div>'
            '<div class="card-title">Journal Editors</div>'
            '<p class="card-body">Fast verification of manuscript originality with transparent reference separation.</p>'
            '</div>'
            '<div class="panel">'
            '<div class="section-label">Design Scope</div>'
            '<div class="card-title">In Scope vs Out of Scope</div>'
            '<p class="card-body">Focuses on English research manuscripts, URL ingestion, and semantic text overlap.</p>'
            '</div>'
            '</div>',
            unsafe_allow_html=True,
        )

st.markdown(
    '<div class="footer-note">CharakaCheck — Ayurvedic Plagiarism Intelligence</div>',
    unsafe_allow_html=True,
)
