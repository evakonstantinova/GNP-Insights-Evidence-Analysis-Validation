import streamlit as st
from common import *

header("Ask GNP AI", "Ask questions in plain language. The AI must distinguish interview evidence from interpretation and admit when the notes do not answer.")
docs = load_interviews()
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
question = st.chat_input("Ask about decision-making, silos, grantee experience, change readiness…")
if question:
    st.session_state.chat_history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)
    system = """You are GNP Interview Analyst, supporting a consulting team. Use only the interview notes supplied in this request.
Answer directly and with nuance. Structure responses as:
- Interview evidence: exact excerpts in quotation marks, each with speaker and source filename.
- What it may mean: clearly labelled analyst interpretation.
- What remains unknown: identify missing evidence.
Do not invent quotes, names, numbers, or events. Do not claim a theme is universal based on one interview. If no source passage supports the answer, say: "The interviews do not contain enough information to answer that." If asked for recommendations, offer a clearly labelled hypothesis grounded in evidence, not a stakeholder view."""
    with st.chat_message("assistant"):
        with st.spinner("Comparing the question against all interview notes…"):
            answer, error = ask_model(system, "QUESTION:\n" + question + "\n\nALL INTERVIEW SOURCES:\n" + evidence_context(docs))
        if answer:
            st.markdown(answer)
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
        else:
            st.error(error)
            matches = retrieve_evidence(question, docs)
            if matches:
                st.markdown("**Relevant source passages found locally (not an AI-generated answer):**")
                for r in matches:
                    st.markdown(f'- **{r["speaker"]}** · `{r["file"]}`, line {r["line"]}: {r["statement"]}')
            else:
                st.info("No close lexical matches were found. This does not prove the interviews contain no answer; connect the AI to perform a full synthesis.")
if st.button("Clear conversation"):
    st.session_state.chat_history = []
    st.rerun()
