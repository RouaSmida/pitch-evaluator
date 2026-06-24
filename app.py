"""
Streamlit UI for the AI Pitch Deck Evaluator.
Run with: streamlit run app.py
"""

import json
from pathlib import Path

import streamlit as st

from llm_module import evaluate_pitch, compute_average_score

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="AI Pitch Deck Evaluator",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ─────────────────────────────────────────────────────────────────
st.markdown("""
<style>
    .verdict-invest  { background:#0d6b3b; color:white; padding:12px 24px;
                       border-radius:8px; font-size:1.4rem; font-weight:700;
                       text-align:center; }
    .verdict-maybe   { background:#7c5c00; color:white; padding:12px 24px;
                       border-radius:8px; font-size:1.4rem; font-weight:700;
                       text-align:center; }
    .verdict-no      { background:#8b1a1a; color:white; padding:12px 24px;
                       border-radius:8px; font-size:1.4rem; font-weight:700;
                       text-align:center; }
    .score-label     { font-weight:600; font-size:0.95rem; }
    .risk-item       { border-left: 3px solid #e74c3c; padding-left:10px;
                       margin-bottom:8px; }
    .strength-item   { border-left: 3px solid #27ae60; padding-left:10px;
                       margin-bottom:8px; }
    .weakness-item   { border-left: 3px solid #f39c12; padding-left:10px;
                       margin-bottom:8px; }
</style>
""", unsafe_allow_html=True)


# ── Sidebar ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.title("⚙️ Settings")

    st.markdown("---")
    st.markdown("### Evaluation Criteria")
    st.markdown("""
- **Clarity** — investor communication quality
- **Narrative** — storytelling & slide flow
- **Problem-Solution Fit** — market & solution alignment
    """)

    st.markdown("---")
    st.markdown("### Narrative Flow Expected")
    for section in ["Cover", "Problem", "Solution", "Product",
                     "Market", "Business Model", "Traction", "GTM", "Team", "Ask"]:
        st.markdown(f"• {section}")


# ── Main UI ────────────────────────────────────────────────────────────────────
st.title("📊 AI Pitch Deck Evaluator")
st.caption("Offline MVP mode is enabled by default. Enter your pitch deck below.")

if "pitch_text" not in st.session_state:
    st.session_state.pitch_text = ""

# Input tabs
tab_text, tab_file, tab_sample = st.tabs(["✏️ Paste Text", "📁 Upload File", "🧪 Sample Deck"])

with tab_text:
    pitch_text_input = st.text_area(
        "Paste your pitch deck content here",
        height=320,
        placeholder="SLIDE 1 — COVER\nCompany: ...\nTagline: ...\n\nSLIDE 2 — PROBLEM\n...",
        key="pitch_text_input",
    )
    st.session_state.pitch_text = pitch_text_input

with tab_file:
    uploaded = st.file_uploader("Upload a .txt pitch deck file", type=["txt"])
    if uploaded:
        st.session_state.pitch_text = uploaded.read().decode("utf-8")
        st.success(f"Loaded: {uploaded.name} ({len(st.session_state.pitch_text)} characters)")

with tab_sample:
    sample_path = Path(__file__).parent / "samples" / "sample_pitch.txt"
    if sample_path.exists():
        sample_content = sample_path.read_text(encoding="utf-8")
        st.code(sample_content[:1200] + "\n...[truncated for display]", language="text")
        if st.button("Use Sample Deck", type="secondary"):
            st.session_state.pitch_text = sample_content
            st.success("Sample pitch deck loaded.")
            st.rerun()
    else:
        st.warning("sample_pitch.txt not found.")


# ── Evaluate button ────────────────────────────────────────────────────────────
st.markdown("---")
col_btn, col_info = st.columns([1, 3])
with col_btn:
    evaluate_btn = st.button("🔍 Evaluate Pitch", type="primary", use_container_width=True)
with col_info:
    st.caption("Evaluation takes 5–15 seconds depending on pitch length.")


if evaluate_btn:
    pitch_text = st.session_state.pitch_text.strip()

    if not pitch_text:
        st.error("Please provide pitch deck content before evaluating.")
    else:
        with st.spinner("Analyzing pitch deck with VC-grade rigor..."):
            try:
                result = evaluate_pitch(pitch_text)
            except ValueError as e:
                st.error(f"Parse error: {e}")
                st.stop()

        avg = compute_average_score(result["scores"])
        verdict = result["verdict"]

        # ── Verdict banner ──────────────────────────────────────────────────
        st.markdown("---")
        vcss = {"Invest": "verdict-invest", "Maybe": "verdict-maybe", "No": "verdict-no"}
        st.markdown(
            f'<div class="{vcss[verdict]}">VERDICT: {verdict.upper()}</div>',
            unsafe_allow_html=True,
        )
        st.markdown(f"> {result['verdict_rationale']}")

        # ── Summary ─────────────────────────────────────────────────────────
        st.subheader("Executive Summary")
        st.info(result["summary"])

        # ── Scores ──────────────────────────────────────────────────────────
        st.subheader("Evaluation Scores")
        c1, c2, c3, c4 = st.columns(4)
        score_map = {
            "Clarity":     result["scores"]["clarity"],
            "Narrative":   result["scores"]["narrative"],
            "Prob-Sol Fit": result["scores"]["problem_solution_fit"],
            "Average":     avg,
        }
        for col, (label, score) in zip([c1, c2, c3, c4], score_map.items()):
            color = "normal" if label != "Average" else "normal"
            col.metric(label, f"{score} / 10")
            col.progress(int(score) / 10)

        # ── Strengths / Weaknesses / Risks ──────────────────────────────────
        col_l, col_r = st.columns(2)

        with col_l:
            st.subheader("✅ Strengths")
            for s in result["strengths"]:
                st.markdown(f'<div class="strength-item">{s}</div>',
                            unsafe_allow_html=True)

            st.subheader("⚠️ Investor Risks")
            for r in result["investor_risks"]:
                st.markdown(f'<div class="risk-item">{r}</div>',
                            unsafe_allow_html=True)

        with col_r:
            st.subheader("△ Weaknesses")
            for w in result["weaknesses"]:
                st.markdown(f'<div class="weakness-item">{w}</div>',
                            unsafe_allow_html=True)

            if result.get("missing_sections"):
                st.subheader("❌ Missing Sections")
                st.error(", ".join(result["missing_sections"]))

        # ── Raw JSON export ──────────────────────────────────────────────────
        st.markdown("---")
        with st.expander("📄 Raw JSON Output"):
            full_result = {"average_score": avg, **result}
            st.json(full_result)
            st.download_button(
                "⬇️ Download JSON",
                data=json.dumps(full_result, indent=2),
                file_name="pitch_evaluation.json",
                mime="application/json",
            )
