import streamlit as st, pandas as pd
from common import *

header("Quote & evidence audit", "Every extracted evidence statement is checked against the exact source line. This verifies source presence, not whether a paraphrase was spoken verbatim.")
docs = load_interviews()
rows = evidence_records(docs)
if not rows:
    st.info("No evidence statements found.")
    st.stop()
df = pd.DataFrame(rows)
verified, total = int(df["verified"].sum()), len(df)
a, b, c = st.columns(3)
a.metric("Statements extracted", total)
b.metric("Exact source-line matches", verified)
c.metric("Failures", total - verified)
if verified == total:
    st.success(f"All {total} extracted statements match their original source lines.")
else:
    st.error("At least one extracted statement does not match its source line. Inspect failures below.")
view = st.selectbox("Show", ["All", "Verified only", "Failures only"])
filtered = df if view == "All" else df[df.verified] if view == "Verified only" else df[~df.verified]
st.dataframe(filtered[["speaker", "file", "line", "verified", "statement", "sha256"]], use_container_width=True, hide_index=True)
st.download_button("Download evidence audit CSV", filtered.to_csv(index=False).encode("utf-8"), "gnp_evidence_audit.csv", "text/csv")
st.caption("The source notes mix paraphrased notes and quotation-marked text. Exact line matching does not convert paraphrased notes into direct quotations.")
