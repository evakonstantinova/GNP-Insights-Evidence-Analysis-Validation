from pathlib import Path
import streamlit as st
from dotenv import load_dotenv

ROOT = Path(__file__).parent
load_dotenv(ROOT / ".env")

st.set_page_config(
    page_title="GNP Insights",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(r"""<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;650;700;750&display=swap');
:root{--ink:#17191c;--muted:#73777d;--green:#246b4b;--green-soft:#edf5ef;--line:#e7e8e9;--canvas:#fafafa}
html,body,[class*="css"]{font-family:Inter,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:var(--ink)}
.stApp{background:var(--canvas)}
.block-container{max-width:1440px;padding-top:1.55rem;padding-bottom:4rem}
h1,h2,h3{font-family:Inter,-apple-system,sans-serif!important;color:var(--ink)!important;letter-spacing:-.045em!important;font-weight:650!important}
h1{font-size:2.45rem!important;line-height:1.12!important}h2{font-size:1.55rem!important}h3{font-size:1.12rem!important;letter-spacing:-.025em!important}
p,li,label,.stMarkdown{font-size:.97rem;line-height:1.68}
[data-testid="stHeader"]{background:rgba(250,250,250,.92)}
[data-testid="stNavigation"]{background:rgba(255,255,255,.92);border:1px solid var(--line);border-radius:16px;padding:.35rem .55rem;margin:0 0 1.8rem;box-shadow:0 2px 12px rgba(0,0,0,.025)}
[data-testid="stNavigation"] a{font-size:.9rem!important;font-weight:550!important;border-radius:10px!important;padding:.62rem .85rem!important;color:#555b60!important}
[data-testid="stNavigation"] a[aria-current="page"]{background:#eef4ef!important;color:var(--green)!important}
.stButton>button,.stDownloadButton>button{border-radius:11px;min-height:2.7rem;font-weight:600;font-size:.92rem;padding:.5rem 1rem;border:1px solid #dfe2e2;box-shadow:none}
.stButton>button[kind="primary"]{background:#246b4b;border-color:#246b4b;color:white}
.stButton>button:hover,.stDownloadButton>button:hover{border-color:#8cae98;color:var(--green)}
[data-testid="stMetric"]{background:#fff;border:1px solid var(--line);border-radius:15px;padding:1rem 1.1rem;box-shadow:0 2px 10px rgba(0,0,0,.018)}
[data-testid="stMetricLabel"]{font-size:.82rem!important;color:var(--muted)!important;font-weight:550}
[data-testid="stMetricValue"]{font-size:1.9rem;font-weight:650;letter-spacing:-.055em;color:var(--ink)}
[data-testid="stExpander"]{border:1px solid var(--line);border-radius:13px;background:#fff}
[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
hr{border-color:var(--line)!important;margin:1.8rem 0!important}
.small-muted{color:var(--muted);font-size:.86rem}
.kicker{font-size:.75rem;text-transform:uppercase;letter-spacing:.1em;color:var(--muted);font-weight:650}
.section-note{color:var(--muted);font-size:.88rem;margin-top:-.35rem}
[data-testid="stAlert"]{border-radius:12px}
</style>""", unsafe_allow_html=True)

pages = [
    st.Page("pages/home.py", title="Home", default=True),
    st.Page("pages/metrics.py", title="KPI Dashboard"),
    st.Page("pages/evidence_review.py", title="Evidence Review"),
    st.Page("pages/chat.py", title="Ask AI"),
]

st.navigation(pages, position="top").run()
