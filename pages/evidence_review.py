import pandas as pd
import streamlit as st
from collections import defaultdict
from common import *

header(
    "Evidence review",
    "Compare themes across interviews and trace every statement back to its original source."
)

docs = load_interviews()
if not docs:
    st.warning("No interview notes are available in data/interviews.")
    st.stop()

records = evidence_records(docs)
matrix = theme_matrix(docs)
speaker_count = len({doc["speaker"] for doc in docs})

# Top-level scope
c1, c2, c3, c4 = st.columns(4)
c1.metric("Interview sources", len(docs))
c2.metric("Interviewees", speaker_count)
c3.metric("Source statements", len(records))
c4.metric("Themes identified", len(matrix))

st.divider()
st.subheader("1. Compare evidence across interviews")
st.caption(
    "Choose a theme to see which interviewees have related statements in their notes. "
    "Theme matching is based on a transparent keyword list, so treat it as a starting point for review."
)

if not matrix:
    st.info("No statements matched the current theme list.")
else:
    theme_names = list(THEMES.keys())
    available_themes = [theme for theme in theme_names if theme in matrix]
    selected_theme = st.selectbox("Select a theme", available_themes)
    theme_rows = matrix[selected_theme]

    by_speaker = defaultdict(list)
    for row in theme_rows:
        by_speaker[row["speaker"]].append(row)

    present = len(by_speaker)
    absent = max(0, speaker_count - present)
    left, right = st.columns(2)
    left.metric("Interviewees with matching statements", f"{present} / {speaker_count}")
    right.metric("Interviewees with no keyword match", absent)

    if present >= 3:
        st.info(f"Related statements were found in {present} interview sources. Review the statements below before treating this as a shared finding.")
    elif present == 2:
        st.warning("Related statements were found in two interview sources. This may indicate a recurring issue, but further review is needed.")
    else:
        st.warning("This theme currently has evidence from only one interview source. Do not present it as an organisation-wide view.")

    st.markdown("**Statements by interviewee**")
    for speaker, items in by_speaker.items():
        with st.expander(f"{speaker} · {len(items)} statement(s)", expanded=True):
            for item in items:
                st.markdown(f'**{item["file"]} · line {item["line"]}**')
                st.write(item["statement"])
                st.caption("Extracted from an interview-note bullet; not necessarily a verbatim spoken quotation.")

st.divider()
st.subheader("2. Review all source statements")
st.caption("Use the filters to inspect the statements and trace each one to its original interview file and line.")

all_speakers = ["All interviewees"] + sorted({row["speaker"] for row in records})
f1, f2 = st.columns(2)
speaker_filter = f1.selectbox("Interviewee", all_speakers)
search_text = f2.text_input("Search statements", placeholder="e.g. approvals, workload, communication")

filtered = records
if speaker_filter != "All interviewees":
    filtered = [row for row in filtered if row["speaker"] == speaker_filter]
if search_text.strip():
    needle = search_text.strip().lower()
    filtered = [row for row in filtered if needle in row["statement"].lower()]

table = pd.DataFrame(filtered)
if table.empty:
    st.info("No statements match these filters.")
else:
    st.dataframe(
        table[["speaker", "file", "line", "statement", "verified"]],
        use_container_width=True,
        hide_index=True,
    )
    st.download_button(
        "Download filtered evidence CSV",
        table.to_csv(index=False).encode("utf-8"),
        file_name="gnp_evidence_review.csv",
        mime="text/csv",
    )

st.divider()
st.subheader("3. Evidence quality checks")
if records:
    normalized = defaultdict(list)
    for row in records:
        normalized[row["statement"].strip().lower()].append(row)

    duplicates = {statement: items for statement, items in normalized.items() if len(items) > 1}
    duplicate_count = sum(len(items) - 1 for items in duplicates.values())
    missing_source = sum(
        1 for row in records
        if not row["file"] or not row["speaker"] or not row["line"]
    )
    failed_matches = sum(1 for row in records if not row["verified"])

    q1, q2, q3 = st.columns(3)
    q1.metric("Repeated statements", duplicate_count)
    q2.metric("Missing source details", missing_source)
    q3.metric("Source-line mismatches", failed_matches)

    if duplicates:
        with st.expander("Review repeated statements"):
            for statement, items in duplicates.items():
                st.write(statement)
                for item in items:
                    st.caption(f'{item["speaker"]} · {item["file"]} · line {item["line"]}')
    else:
        st.success("No identical repeated statements were found.")

    if missing_source == 0 and failed_matches == 0:
        st.success("All extracted statements have source details and match the source-line format.")
    else:
        st.warning("Some statements need a source-detail or source-line review.")

st.caption(
    "Important: these checks confirm traceability within the supplied notes. "
    "They do not prove that a note bullet is a verbatim transcript or independently validate the meaning of a theme."
)
