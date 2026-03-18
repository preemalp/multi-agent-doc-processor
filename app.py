import json
import tempfile
from pathlib import Path

import pandas as pd
import streamlit as st

from core.graph import build_graph
from core.database import save_result, save_error, get_all_results, get_result_by_id
from ingestion.loader import load_document

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Multi-Agent Document Processor",
    page_icon="🤖",
    layout="wide",
)

# ── Header ─────────────────────────────────────────────────────────────────────
st.title("🤖 Multi-Agent Document Processor")
st.caption("Powered by LangGraph + Vertex AI (Gemini 2.0 Flash)")

st.markdown("""
**Pipeline:** Upload a document → Supervisor routes to 3 specialist agents → Results aggregated & stored

| Agent | Role |
|---|---|
| 📝 Summarizer | Generates a concise 4-6 sentence summary |
| 🔍 Extractor | Pulls entities, dates, amounts, topics, doc type |
| ❓ Q&A Agent | Answers 5 preset questions about the document |
""")

st.divider()

# ── Upload & Process ───────────────────────────────────────────────────────────
st.subheader("📤 Upload & Process")

col1, col2 = st.columns([2, 1])

with col1:
    uploaded = st.file_uploader(
        "Upload a document",
        type=["pdf", "docx", "txt", "md"],
        help="Supported: PDF, DOCX, TXT, Markdown",
    )

with col2:
    st.markdown("#### Sample documents")
    st.markdown("Add sample `.txt` files to `sample_docs/` and they'll appear here.")
    sample_dir = Path("sample_docs")
    samples = list(sample_dir.glob("*.txt")) + list(sample_dir.glob("*.pdf")) if sample_dir.exists() else []
    selected_sample = st.selectbox("Or choose a sample", ["None"] + [s.name for s in samples])

# Determine source
source_path = None
source_name = None

if uploaded:
    suffix = Path(uploaded.name).suffix
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(uploaded.read())
        source_path = tmp.name
        source_name = uploaded.name

elif selected_sample and selected_sample != "None":
    source_path = str(sample_dir / selected_sample)
    source_name = selected_sample

# Process button
if source_path:
    if st.button("🚀 Process Document", type="primary", use_container_width=True):
        with st.status("Running agent pipeline...", expanded=True) as status:
            try:
                st.write("📄 Loading document...")
                text = load_document(source_path)
                st.write(f"✅ Loaded {len(text):,} characters")

                st.write("📝 Summarizer agent running...")
                st.write("🔍 Extractor agent running...")
                st.write("❓ Q&A agent running...")

                graph = build_graph()
                result = graph.invoke({
                    "filename": source_name,
                    "text": text,
                    "summary": None,
                    "extracted": None,
                    "qa": None,
                    "final_output": None,
                    "error": None,
                })

                output = result["final_output"]
                save_result(source_name, output)

                st.write("✅ All agents complete. Results saved to audit trail.")
                status.update(label="Pipeline complete!", state="complete")

                # ── Display results ────────────────────────────────────────────
                st.divider()
                st.subheader("📊 Results")

                tab1, tab2, tab3 = st.tabs(["📝 Summary", "🔍 Extracted Data", "❓ Q&A Answers"])

                with tab1:
                    st.markdown(output["summary"])

                with tab2:
                    extracted = output["extracted_data"]
                    c1, c2 = st.columns(2)
                    with c1:
                        st.markdown("**Document Type**")
                        st.info(extracted.get("document_type", "Unknown"))
                        st.markdown("**Key Topics**")
                        for t in extracted.get("key_topics", []):
                            st.markdown(f"- {t}")
                    with c2:
                        st.markdown("**Entities**")
                        for e in extracted.get("entities", []):
                            st.markdown(f"- {e}")
                        st.markdown("**Dates**")
                        for d in extracted.get("dates", []):
                            st.markdown(f"- {d}")
                        st.markdown("**Amounts**")
                        for a in extracted.get("amounts", []):
                            st.markdown(f"- {a}")

                with tab3:
                    for question, answer in output["qa_answers"].items():
                        with st.expander(question):
                            st.write(answer)

                if result.get("error"):
                    st.warning(f"⚠️ Partial error: {result['error']}")

            except Exception as e:
                save_error(source_name or "unknown", str(e))
                status.update(label="Pipeline failed", state="error")
                st.error(f"❌ Error: {e}")

# ── Audit Trail ────────────────────────────────────────────────────────────────
st.divider()
st.subheader("📋 Audit Trail")

rows = get_all_results()

if not rows:
    st.info("No documents processed yet. Upload one above to get started.")
else:
    # Summary table
    df = pd.DataFrame([{
        "ID": r["id"],
        "Filename": r["filename"],
        "Processed At": r["processed_at"][:19].replace("T", " "),
        "Status": r["status"],
        "Summary Preview": (r.get("summary") or "")[:80] + "...",
    } for r in rows])

    st.dataframe(df, use_container_width=True, hide_index=True)

    # Detail viewer
    st.markdown("#### View full result")
    doc_ids = [r["id"] for r in rows]
    selected_id = st.selectbox("Select document ID", doc_ids)

    if selected_id:
        record = get_result_by_id(selected_id)
        if record and record["status"] == "success":
            t1, t2, t3 = st.tabs(["Summary", "Extracted Data", "Q&A"])
            with t1:
                st.write(record.get("summary", ""))
            with t2:
                try:
                    st.json(json.loads(record.get("extracted_data", "{}")))
                except Exception:
                    st.write(record.get("extracted_data", ""))
            with t3:
                try:
                    qa = json.loads(record.get("qa_answers", "{}"))
                    for q, a in qa.items():
                        with st.expander(q):
                            st.write(a)
                except Exception:
                    st.write(record.get("qa_answers", ""))
        elif record and record["status"] == "error":
            st.error(f"This document failed: {record.get('error_message', '')}")
