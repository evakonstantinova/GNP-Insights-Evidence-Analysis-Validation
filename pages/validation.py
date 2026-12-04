import streamlit as st
import pandas as pd
from common import *

header(
    "Evidence validation",
    "Trace each proposed finding to source material, test whether stakeholders converge or disagree, and distinguish evidence from interpretation."
)

docs = load_interviews()
if not docs:
    st.warning("No interview notes are available.")
    st.stop()

records = evidence_records(docs)
matrix = theme_matrix(docs)
fact_path = ROOT / "data" / "GNP_fact_pack.xlsx"

st.subheader("Validation standard")
st.markdown(
    "A finding is not treated as validated merely because a keyword appears. "
    "This page separates **source traceability**, **cross-interview corroboration**, "
    "**quantitative consistency**, and **analyst interpretation**."
)

# Scope and integrity indicators
source_count = len(docs)
statement_count = len(records)
speaker_count = len({d["speaker"] for d in docs})
a, b, c = st.columns(3)
a.metric("Interview sources", source_count)
b.metric("Extracted note statements", statement_count)
c.metric("Distinct interviewees", speaker_count)

st.divider()
st.subheader("1. Cross-interview evidence review")
st.caption(
    "The initial grouping below uses the transparent keyword taxonomy already used in AI Analysis. "
    "It is a review aid, not an AI-verified semantic classification."
)

if not matrix:
    st.info("No theme matches were generated from the current taxonomy.")
else:
    theme_names = list(matrix.keys())
    selected_theme = st.selectbox("Select a theme to validate", theme_names)
    theme_rows = matrix[selected_theme]
    per_speaker = {}
    for row in theme_rows:
        per_speaker.setdefault(row["speaker"], []).append(row)

    supporting_speakers = len(per_speaker)
    total_speakers = len({d["speaker"] for d in docs})
    if supporting_speakers >= 3:
        st.info(f"Review signal: statements tagged to this theme appear in {supporting_speakers} of {total_speakers} interview sources. This is a cross-source signal, not proof that the stakeholders independently endorse the same interpretation.")
    elif supporting_speakers == 2:
        st.info(f"Review signal: statements tagged to this theme appear in {supporting_speakers} interview sources. Further corroboration may be needed.")
    else:
        st.warning(f"Limited cross-source signal: statements tagged to this theme appear in {supporting_speakers} interview source(s). Do not describe this as an organisation-wide consensus.")

    st.markdown("**Source statements**")
    for speaker, items in per_speaker.items():
        with st.expander(f"{speaker} · {len(items)} tagged statement(s)", expanded=True):
            for item in items:
                st.markdown(f'`{item["file"]}` · line {item["line"]}')
                st.write(item["statement"])
                st.caption("Source type: interview note bullet. Do not present as a verbatim spoken quotation unless independently confirmed in the notes.")

    st.markdown("**Manual validation notes**")
    st.text_area(
        "Record agreement, disagreement, context or evidence gaps",
        key=f"validation_notes_{selected_theme}",
        placeholder="For example: COO and Project Manager describe approval delays; Head of Learning describes a different cause. Check whether these refer to the same process."
    )

st.divider()
st.subheader("2. Quantitative cross-check")
if not fact_path.exists():
    st.warning("Fact pack not found at data/GNP_fact_pack.xlsx. Quantitative cross-check is unavailable.")
else:
    try:
        perception = pd.read_excel(fact_path, sheet_name="Perception surveys", header=2).dropna(subset=["Measure"])
        cycles = pd.read_excel(fact_path, sheet_name="Grant cycle times", header=2).dropna(subset=["Program area"])
        decisions = pd.read_excel(fact_path, sheet_name="Decision-making", header=2).dropna(subset=["Measure"])
        workforce = pd.read_excel(fact_path, sheet_name="Workforce", header=2).dropna(subset=["Measure"])

        metric_groups = {
            "Perception surveys": perception,
            "Grant cycle times": cycles,
            "Decision-making": decisions,
            "Workforce": workforce,
        }
        metric_group = st.selectbox("Fact-pack worksheet", list(metric_groups.keys()))
        selected_df = metric_groups[metric_group]
        st.dataframe(selected_df, use_container_width=True, hide_index=True)
        st.caption("These are figures as extracted in the supplied fact pack. The case brief says they have not been audited. A quantitative pattern can be consistent with an interview theme without proving its cause.")
    except Exception as exc:
        st.error(f"Could not read one or more fact-pack worksheets: {exc}")

st.divider()
st.subheader("3. AI-assisted validation review")
st.caption(
    "Optional. The model receives the interview notes and fact-pack tables. "
    "It must cite exact source text, identify conflicting perspectives, and label unsupported conclusions."
)

if st.button("Run validation review", type="primary"):
    fact_context = ""
    if fact_path.exists():
        try:
            parts = []
            for sheet in ["Perception surveys", "Grant cycle times", "Decision-making", "Workforce"]:
                frame = pd.read_excel(fact_path, sheet_name=sheet, header=2)
                parts.append(f"FACT PACK SHEET: {sheet}\n{frame.to_string(index=False)}")
            fact_context = "\n\n".join(parts)
        except Exception as exc:
            fact_context = f"Fact pack could not be parsed: {exc}"

    system = """You are an evidence-validation analyst supporting a management consulting case.
Use ONLY the supplied five interview notes and fact-pack tables.
Produce:
1. Three candidate findings, ranked by strength of evidence (not by drama).
2. For each: exact source excerpts copied character-for-character, speaker, filename and line number where available.
3. Cross-interview convergence: name which interviewees support the same proposition and explain whether the evidence is genuinely independent or merely related.
4. Contradictions and materially different explanations, including stakeholders who do not support the proposition.
5. Quantitative cross-check: identify metrics that are consistent, inconsistent, or unrelated. Quote exact figures and periods from the supplied fact pack.
6. Evidence gaps and what would need to be checked with GNP.
7. A validation verdict for each finding: Strongly corroborated / Partially corroborated / Single-source / Not supported.
Rules: Do not invent quotations, line numbers, metrics, trends or causal explanations. Do not turn paraphrased interview-note bullets into direct quotations; label them as source-note statements. A metric correlation does not prove causation. The fact pack is unaudited. Explicitly say "not evidenced in the supplied materials" when appropriate. Separate source evidence from analyst inference."""

    user = (
        "INTERVIEW NOTES:\n\n" + evidence_context(docs) +
        "\n\nFACT PACK:\n\n" + fact_context
    )
    answer, error = ask_model(system, user, temperature=0.0)
    if answer:
        st.session_state["evidence_validation_result"] = answer
    else:
        st.error(error)

if st.session_state.get("evidence_validation_result"):
    st.markdown(st.session_state["evidence_validation_result"])
    st.download_button(
        "Download validation review",
        st.session_state["evidence_validation_result"].encode("utf-8"),
        file_name="gnp_evidence_validation_review.md",
        mime="text/markdown"
    )

st.divider()
st.subheader("4. Source integrity audit")
audit_rows = evidence_records(docs)
if audit_rows:
    audit_df = pd.DataFrame(audit_rows)
    matched = int(audit_df["verified"].sum())
    total = len(audit_df)
    x, y, z = st.columns(3)
    x.metric("Extracted statements", total)
    y.metric("Exact line matches", matched)
    z.metric("Unmatched", total - matched)
    st.dataframe(
        audit_df[["speaker", "file", "line", "verified", "statement"]],
        use_container_width=True,
        hide_index=True
    )
    st.caption(
        "An exact line match confirms that the note text exists in the source file. "
        "It does not establish that the wording was spoken verbatim: the interview notes contain both paraphrases and direct quotations."
    )
