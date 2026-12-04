import streamlit as st
from common import *
docs=load_interviews(); rows=bullet_records(docs)
st.markdown('<div class="hero"><div class="eyebrow">GNP FOUNDATION · INSIGHTS WORKSPACE</div><h1>Make sense of the evidence.</h1><p>One place to explore the five leadership interviews, examine the quantitative baseline and build a defensible case for change.</p></div>',unsafe_allow_html=True)
a,b,c=st.columns(3)
a.metric('Interview sources',len(docs),'5 core case interviews')
b.metric('Evidence statements',len(rows),'extracted from source notes')
c.metric('Exact source matches',f"{sum(x['verified'] for x in rows)}/{len(rows)}" if rows else '—','line-level check')
st.markdown('## Workspace')
st.markdown('<p class="section-note">Choose a work area to continue.</p>',unsafe_allow_html=True)
cols=st.columns(3)
items=[('01','Interview library','Read the original notes, search across sources and add further interviews.','Interviews'),('02','AI analysis','Compare stakeholder perspectives, recurring themes and tensions.','Analysis'),('03','Metrics & performance','Explore the fact pack and the organisation’s quantitative baseline.','Metrics'),('04','Ask GNP AI','Ask a question grounded in the interview material.','Ask AI'),('05','Options for change','Develop practical, evidence-led interventions and measures.','Options'),('06','Evidence audit','Inspect extracted statements against their original source lines.','Evidence audit')]
paths={'Interviews':'pages/interviews.py','Analysis':'pages/analysis.py','Metrics':'pages/metrics.py','Ask AI':'pages/chat.py','Options':'pages/recommendations.py','Evidence audit':'pages/audit.py'}
for i,(num,title,desc,dest) in enumerate(items):
    with cols[i%3]:
        st.markdown(f'<div class="card"><div class="symbol">{num}</div><h3>{title}</h3><p>{desc}</p></div>',unsafe_allow_html=True)
        if st.button(f'Open {title}  →',key=f'go{i}',use_container_width=True): st.switch_page(paths[dest])
st.caption('Evidence integrity: interview notes contain both paraphrased notes and direct quotations. Exact line matching confirms source presence, not verbatim speech.')
