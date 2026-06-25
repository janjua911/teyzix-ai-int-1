"""
AI-Powered Document Summarization System — Streamlit UI
Task ID: AI-INT-1 | Teyzix Core Internship (June Batch)
Author: Hassan | FA23-BAI-019 | COMSATS University Islamabad

Run:
    streamlit run app.py
"""

import streamlit as st
import io
import os
import tempfile

from summarizer import summarize, analyze_document
from file_handler import load_text_file, load_pdf_file, export_summary

# ─── Page Config ──────────────────────────────────────────────────────────────

st.set_page_config(
    page_title="AI Summarizer | Teyzix Core",
    page_icon="📄",
    layout="wide",
)

# ─── Custom CSS ───────────────────────────────────────────────────────────────

st.markdown("""
<style>
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1a7a4a;
        margin-bottom: 0;
    }
    .sub-title {
        color: #555;
        font-size: 0.95rem;
        margin-top: 0;
    }
    .summary-box {
        background: #f0faf4;
        border-left: 4px solid #1a7a4a;
        border-radius: 6px;
        padding: 18px 22px;
        font-size: 1.0rem;
        line-height: 1.7;
        color: #1a1a1a;
    }
    .metric-card {
        background: #ffffff;
        border: 1px solid #e0e0e0;
        border-radius: 8px;
        padding: 12px 16px;
        text-align: center;
    }
    .kw-badge {
        display: inline-block;
        background: #e6f4ec;
        color: #1a7a4a;
        border-radius: 20px;
        padding: 4px 12px;
        margin: 3px;
        font-size: 0.85rem;
        font-weight: 600;
    }
    .section-header {
        font-size: 1.1rem;
        font-weight: 700;
        color: #1a7a4a;
        border-bottom: 2px solid #1a7a4a22;
        padding-bottom: 4px;
        margin-top: 8px;
    }
    footer {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

# ─── Header ───────────────────────────────────────────────────────────────────

st.markdown('<p class="main-title">📄 AI Document Summarization System</p>', unsafe_allow_html=True)
st.markdown('<p class="sub-title">Teyzix Core Internship — Task AI-INT-1 &nbsp;|&nbsp; Hassan (FA23-BAI-019)</p>', unsafe_allow_html=True)
st.divider()

# ─── Sidebar Controls ─────────────────────────────────────────────────────────

with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/thumb/1/1a/24x-SVG-globe.svg/240px-24x-SVG-globe.svg.png", width=60)
    st.markdown("### ⚙️ Settings")

    method = st.radio(
        "Summarization Method",
        options=["tfidf", "frequency"],
        format_func=lambda x: "TF-IDF (Recommended)" if x == "tfidf" else "Word Frequency",
        help="TF-IDF gives better quality; Frequency is faster.",
    )

    ratio = st.slider(
        "Summary Length",
        min_value=0.1,
        max_value=0.7,
        value=0.3,
        step=0.05,
        help="Fraction of original sentences to keep.",
        format="%.0f%%",
    )
    st.caption(f"Keeping ~{int(ratio*100)}% of sentences")

    st.markdown("---")
    st.markdown("### 📥 Input Source")
    input_mode = st.radio("Choose input type", ["📝 Paste Text", "📂 Upload File"])

    st.markdown("---")
    st.markdown("### ℹ️ About")
    st.caption("Extractive NLP summarization using NLTK. Supports .txt and .pdf files.")

# ─── Input Area ───────────────────────────────────────────────────────────────

text = ""

if input_mode == "📝 Paste Text":
    st.markdown('<p class="section-header">✍️ Paste Your Document</p>', unsafe_allow_html=True)
    text = st.text_area(
        label="Input Text",
        placeholder="Paste your article, report, or document here...",
        height=250,
        label_visibility="collapsed",
    )

else:
    st.markdown('<p class="section-header">📂 Upload a Document</p>', unsafe_allow_html=True)
    uploaded = st.file_uploader(
        "Upload .txt or .pdf",
        type=["txt", "pdf"],
        label_visibility="collapsed",
    )
    if uploaded:
        suffix = "." + uploaded.name.split(".")[-1].lower()
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded.read())
            tmp_path = tmp.name
        try:
            if suffix == ".txt":
                text = load_text_file(tmp_path)
            else:
                text = load_pdf_file(tmp_path)
            os.unlink(tmp_path)
            st.success(f"✅ Loaded **{uploaded.name}** — {len(text.split())} words")
        except Exception as e:
            st.error(f"❌ {e}")

# ─── Summarize Button ─────────────────────────────────────────────────────────

col_btn, col_clear = st.columns([1, 5])
with col_btn:
    run = st.button("🚀 Summarize", type="primary", use_container_width=True)

if run:
    if not text or not text.strip():
        st.warning("⚠️ Please provide some text first.")
    else:
        with st.spinner("Analyzing document..."):
            try:
                result   = summarize(text, ratio=ratio, method=method)
                analytics = analyze_document(text)
            except Exception as e:
                st.error(f"❌ Error: {e}")
                st.stop()

        st.divider()

        # ── Metrics Row ──────────────────────────────────────────────────────
        st.markdown('<p class="section-header">📊 Document Analytics</p>', unsafe_allow_html=True)

        total_sent  = analytics["total_sentences"]
        kept_sent   = len(result["selected_indices"])
        compression = round((1 - kept_sent / max(total_sent, 1)) * 100, 1)

        m1, m2, m3, m4, m5 = st.columns(5)
        m1.metric("Total Words",      analytics["total_words"])
        m2.metric("Unique Words",     analytics["unique_words"])
        m3.metric("Sentences",        total_sent)
        m4.metric("Summary Sentences", kept_sent)
        m5.metric("Compression",      f"{compression}%")

        # ── Keywords ─────────────────────────────────────────────────────────
        st.markdown('<p class="section-header">🔑 Top Keywords</p>', unsafe_allow_html=True)
        kw_html = " ".join(
            f'<span class="kw-badge">{w} <b>({c})</b></span>'
            for w, c in analytics["top_keywords"][:12]
        )
        st.markdown(kw_html, unsafe_allow_html=True)

        st.divider()

        # ── Summary ──────────────────────────────────────────────────────────
        st.markdown('<p class="section-header">✅ Generated Summary</p>', unsafe_allow_html=True)
        st.markdown(
            f'<div class="summary-box">{result["summary"]}</div>',
            unsafe_allow_html=True,
        )

        # ── Export ───────────────────────────────────────────────────────────
        st.download_button(
            label="⬇️  Download Summary (.txt)",
            data=result["summary"],
            file_name="summary.txt",
            mime="text/plain",
            use_container_width=False,
        )

        # ── Sentence Importance ──────────────────────────────────────────────
        with st.expander("📈 Sentence Importance Scores (top 5)"):
            for i, (sent, score) in enumerate(
                list(analytics["sentence_importance"].items())[:5], 1
            ):
                display = sent if len(sent) <= 130 else sent[:127] + "..."
                st.markdown(f"**{i}.** `[{score}]` {display}")

        # ── Original vs Summary side-by-side ─────────────────────────────────
        with st.expander("🔀 Original vs Summary (side by side)"):
            c1, c2 = st.columns(2)
            with c1:
                st.markdown("**📄 Original Text**")
                st.text_area("original", text, height=300, label_visibility="collapsed")
            with c2:
                st.markdown("**✅ Summary**")
                st.text_area("summary", result["summary"], height=300, label_visibility="collapsed")

# ─── Footer ───────────────────────────────────────────────────────────────────

st.divider()
st.caption("AI-INT-1 · Teyzix Core Internship June Batch · Hassan AFZAL JANJUA")
