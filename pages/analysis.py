import streamlit as st
from common import *

header("AI analysis", "Evidence first: browse recurring themes and source statements, then ask AI to synthesise tensions and implications.")
docs = load_interviews()
if not docs:
    st.warning("No interview notes found.")
    st.stop()
matrix = theme_matrix(docs)
total = sum(len(v) for v in matrix.values())
a, b, c = st.columns(3)
a.metric("Sources analysed", len(docs))
b.metric("Evidence statements", len(evidence_records(docs)))
c.metric("Theme matches", total)
st.subheader("Themed evidence matrix")
st.caption("Theme tagging is a transparent first-pass classifier based on visible terms. A statement can appear under multiple themes; tags are prompts for review, not proof of causation.")
if matrix:
    selected = st.selectbox("Choose a theme", list(matrix.keys()))
    rows = matrix[selected]
    st.markdown(f"**{len(rows)} supporting statements**")
    for r in rows:
        with st.container(border=True):
            st.markdown(f'**{r["speaker"]}** · `{r["file"]}` · line {r["line"]}')
            st.write(r["statement"])
else:
    st.info("No theme matches found. Review the source notes or adjust the theme taxonomy in common.py.")
st.divider()
st.subheader("Cross-interview synthesis")
if st.button("Generate AI synthesis", type="primary"):
    system = """You are a senior organisational transformation analyst. Analyse every supplied interview in full.
Return: (1) three highest-priority themes, ranked with rationale; (2) convergence and contradictions by stakeholder; (3) root causes versus symptoms; (4) strengths to preserve; (5) risks and practical implications.
Every stakeholder claim must have an exact supporting excerpt copied from the source and attributed with speaker and filename. Never invent quotations or numerical facts. Clearly label analyst inference. If evidence is absent, say so. Avoid generic agile slogans and do not assume a restructure is automatically best."""
    result, err = ask_model(system, evidence_context(docs))
    if result:
        st.session_state["theme_analysis"] = result
    else:
        st.error(err)
if st.session_state.get("theme_analysis"):
    st.markdown(st.session_state["theme_analysis"])
