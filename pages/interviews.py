import streamlit as st
from common import *

header("Interview library", "All five original GNP interviews are included. Add further .txt notes and they will be saved into this project for the next run.")
uploaded = st.file_uploader("Upload additional interview notes", type=["txt"], accept_multiple_files=True,
    help="The five original GNP interview notes are already included. Additional files are stored in data/interviews.")
if uploaded:
    saved, skipped = save_interviews(uploaded)
    if saved:
        st.success("Saved: " + ", ".join(saved))
    if skipped:
        st.info("Already present, not duplicated: " + ", ".join(skipped))
    st.rerun()

docs = load_interviews()
core_count = sum(d["core"] for d in docs)
a, b, c = st.columns(3)
a.metric("Interview files", len(docs))
b.metric("Original case interviews", f"{core_count}/5")
c.metric("Additional interviews", max(0, len(docs) - core_count))
query = st.text_input("Search all interview notes", placeholder="Try: decision rights, grant delays, role clarity…")
speaker_filter = st.selectbox("Filter by interviewee", ["All interviewees"] + [d["speaker"] for d in docs])
shown = 0
for d in docs:
    if speaker_filter != "All interviewees" and d["speaker"] != speaker_filter:
        continue
    if query and query.casefold() not in d["text"].casefold():
        continue
    shown += 1
    with st.expander(f'{d["speaker"]} · {d["file"]}', expanded=bool(query)):
        st.caption(f'SHA-256: {d["sha256"][:20]}…')
        st.text(d["text"])
if shown == 0:
    st.info("No files match the current filters.")
st.caption("Uploaded files persist in this project folder. They are sent to the configured AI provider only when you run an AI feature.")
