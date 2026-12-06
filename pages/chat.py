import streamlit as st
from common import *

header(
    "Ask GNP AI",
    "Ask questions about the five interviews. Answers should be grounded in the source notes and clearly identify what the interviews do not establish."
)

docs = load_interviews()
if not docs:
    st.warning("No interview notes are available.")
    st.stop()

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

for message in st.session_state.chat_history:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])

question = st.chat_input("Ask about approvals, silos, workload, grantee experience or change…")

if question:
    st.session_state.chat_history.append({"role": "user", "content": question})
    with st.chat_message("user"):
        st.markdown(question)

    matches = retrieve_evidence(question, docs, limit=18)

    with st.chat_message("assistant"):
        if not matches:
            answer = (
                "I couldn't find a sufficiently close match in the interview-note statements to answer this confidently. "
                "That does not prove the topic was never discussed; it means this search did not find supporting statements."
            )
            st.markdown(answer)
            st.session_state.chat_history.append({"role": "assistant", "content": answer})
        else:
            evidence_block = "\n\n".join(
                f"INTERVIEWEE: {row['speaker']}\n"
                f"SOURCE FILE: {row['file']}\n"
                f"LINE: {row['line']}\n"
                f"SOURCE-NOTE STATEMENT: {row['statement']}"
                for row in matches
            )

            system = """You are GNP Interview Analyst. Answer using ONLY the source-note statements supplied in the user message.
Rules:
- Do not use outside knowledge or invent facts, quotes, speakers, filenames, or line numbers.
- Use only statements that directly support the answer.
- Reproduce source-note statements exactly when quoting them. Do not silently rewrite them as direct speech.
- Attribute every supporting statement to the named interviewee and source file; include the line number.
- If the supplied statements do not answer the question, say: "The supplied interview evidence does not contain enough information to answer that."
- Distinguish what the notes explicitly say from any interpretation.
- Do not claim that a view is shared across the organisation unless the supplied evidence supports that.
- Keep the answer concise and structured under: "What the interviews say", "What this may suggest" (only if justified), and "What remains unknown"."""

            with st.spinner("Finding relevant statements and preparing a source-based answer…"):
                answer, error = ask_model(
                    system,
                    "QUESTION:\n" + question + "\n\nRETRIEVED SOURCE STATEMENTS:\n" + evidence_block,
                    temperature=0.0,
                )

            if answer:
                st.markdown(answer)
                st.session_state.chat_history.append({"role": "assistant", "content": answer})
            else:
                st.error(error)
                st.markdown("**Relevant source statements found by the local keyword search:**")
                for row in matches:
                    st.markdown(
                        f'- **{row["speaker"]}** · `{row["file"]}`, line {row["line"]}: {row["statement"]}'
                    )

if st.button("Clear conversation"):
    st.session_state.chat_history = []
    st.rerun()
