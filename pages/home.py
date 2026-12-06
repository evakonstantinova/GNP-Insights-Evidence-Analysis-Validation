import streamlit as st
from common import *

docs = load_interviews()
rows = bullet_records(docs)

st.markdown(
    '<div class="hero">'
    '<div class="eyebrow">GNP FOUNDATION · INSIGHTS WORKSPACE</div>'
    '<h1>Make sense of the evidence.</h1>'
    '<p>One place to explore the five leadership interviews, examine the quantitative baseline and build a defensible case for change.</p>'
    '</div>',
    unsafe_allow_html=True,
)

a, b, c = st.columns(3)
a.metric("Interview sources", len(docs), "Core case interviews")
b.metric("Evidence statements", len(rows), "Extracted from source notes")
c.metric(
    "Exact source matches",
    f"{sum(row['verified'] for row in rows)}/{len(rows)}" if rows else "—",
    "Line-level source check",
)

st.markdown("## Workspace")
st.markdown('<p class="section-note">Choose a work area to continue.</p>', unsafe_allow_html=True)

cols = st.columns(3)
items = [
    ("01", "KPI Dashboard", "Explore the quantitative baseline, perception trends, grant cycle times and organisational measures.", "pages/metrics.py"),
    ("02", "Evidence Review", "Compare themes across interviews, inspect source statements and review evidence traceability.", "pages/evidence_review.py"),
    ("03", "Ask AI", "Ask questions about the interview material and receive answers linked to relevant source statements.", "pages/chat.py"),
]

for index, (number, title, description, destination) in enumerate(items):
    with cols[index]:
        st.markdown(
            f'<div class="card"><div class="symbol">{number}</div>'
            f'<h3>{title}</h3><p>{description}</p></div>',
            unsafe_allow_html=True,
        )
        if st.button(f"Open {title}  →", key=f"home_open_{index}", use_container_width=True):
            st.switch_page(destination)

st.caption(
    "Evidence integrity: interview notes contain both paraphrased notes and direct quotations. "
    "Exact line matching confirms source presence, not verbatim speech."
)
