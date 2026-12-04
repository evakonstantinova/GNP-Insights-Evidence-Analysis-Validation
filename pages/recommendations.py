import streamlit as st
from common import *
header('Recommendations','A working space for translating evidence into a practical case for change. Treat these as hypotheses to test, not final client advice.')
docs=load_interviews()
if st.button('Draft evidence-led options',type='primary'):
    system='''Act as a strategy consultant. Based only on these interview notes, draft three prioritised transformation options. For each: problem addressed, evidence with exact excerpts and source attribution, practical intervention, implementation risks, and measures to monitor. Distinguish evidence from consultant judgement. Do not invent numerical baselines or targets. Consider preserving mission, values, community connection and peer strengths. Avoid assuming a full restructure is automatically best.'''
    ans,err=ask_model(system,evidence_context(docs))
    if ans: st.session_state['recommendations']=ans
    else: st.error(err)
if st.session_state.get('recommendations'): st.markdown(st.session_state['recommendations'])
else:
    st.info('Generate options when you are ready. The analysis will use the interview evidence and will not invent metrics. The quantitative baseline belongs on the Metrics page once the fact pack is available.')
st.subheader('Measures worth considering')
for x in ['Grant cycle time, segmented by program area','Grantee perception and satisfaction','Staff perception and engagement','Decision turnaround time and escalation rate','Cross-functional work and handoff delays','Role clarity and workload equity in matrix teams']:
    st.markdown(f'- {x}')
st.caption('These are candidate measures, not reported GNP baseline values.')
