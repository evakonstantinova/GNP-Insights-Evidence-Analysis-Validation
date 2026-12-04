import streamlit as st, pandas as pd
from common import *

header("Metrics & performance", "A compact view of the quantitative baseline supplied in the GNP fact pack. All figures are reproduced as provided; the source notes they have not been audited.")
path = ROOT / "data" / "GNP_fact_pack.xlsx"
if not path.exists():
    st.error("Fact pack not found. Place GNP_fact_pack.xlsx in data/.")
    st.stop()

book = pd.ExcelFile(path)
perception = pd.read_excel(path, sheet_name="Perception surveys", header=2).dropna(subset=["Measure"])
cycles = pd.read_excel(path, sheet_name="Grant cycle times", header=2).dropna(subset=["Program area"])
decisions = pd.read_excel(path, sheet_name="Decision-making", header=2).dropna(subset=["Measure"])
workforce = pd.read_excel(path, sheet_name="Workforce", header=2).dropna(subset=["Measure"])

def value(df, label, col="Value"):
    r=df.loc[df.iloc[:,0].astype(str).str.strip()==label]
    return r.iloc[0][col] if len(r) else None

def show_metric(col, label, val, delta=None, help_text=None, delta_color="normal"):
    # Explicit delta direction is important: Streamlit otherwise may interpret
    # descriptive strings (e.g. "−6 pp vs 2024") as positive movement.
    col.metric(label, val, delta=delta, delta_color=delta_color, help=help_text)

st.markdown('<div class="kicker">Current baseline · 2026</div>', unsafe_allow_html=True)
a,b,c,d=st.columns(4)
show_metric(a,"Grantee satisfaction","48%","-6 pp vs 2024",delta_color="normal")
show_metric(b,"Employee engagement","59%","-4 pp vs 2024",delta_color="normal")
show_metric(c,"Median grant cycle","108 days","+7 days vs FY2024",delta_color="inverse")
show_metric(d,"Decisions deferred","34%",help_text="Share of Executive Council decisions deferred at least one meeting cycle. No historical comparator is supplied.")
st.caption("Red indicates an adverse movement: satisfaction and engagement fell, while the grant cycle became longer. ‘pp’ means percentage points. Decisions deferred has no comparison period in the fact pack.")

st.divider()
st.subheader("Perception measures")
st.markdown('<div class="section-note">Select one measure to inspect its trend across the three survey cycles.</div>',unsafe_allow_html=True)
# Exclude explanatory/source-note rows: only keep rows with at least one numeric survey value.
cycle_cols = ["2022 cycle", "2024 cycle", "2026 cycle"]
for c in cycle_cols:
    perception[c] = pd.to_numeric(perception[c], errors="coerce")
valid_perception = perception.loc[perception[cycle_cols].notna().any(axis=1)].copy()
metric_options = valid_perception["Measure"].astype(str).str.strip().tolist()
preferred = [
    "Grantee satisfaction (top-2-box, %)",
    "Grantee: 'easy to work with' (agree, %)",
    "Grantee: 'would recommend working with GNP' (%)",
    "Employee engagement (favourable, %)",
    "Staff: 'decisions are made at the right level' (agree, %)",
    "Staff: 'I understand how my role fits GNP's strategy' (agree, %)",
]
metric_options = [m for m in preferred if m in metric_options] + [m for m in metric_options if m not in preferred]
selected_metric = st.selectbox("Choose a perception measure", metric_options, key="selected_perception_metric")
metric_row = valid_perception.loc[valid_perception["Measure"].astype(str).str.strip() == selected_metric].iloc[0]
metric_series = pd.DataFrame({
    "Survey cycle": ["2022", "2024", "2026"],
    "Percentage": [metric_row.get("2022 cycle"), metric_row.get("2024 cycle"), metric_row.get("2026 cycle")]
})
metric_series["Percentage"] = pd.to_numeric(metric_series["Percentage"], errors="coerce")
chart_col, detail_col = st.columns([2, 1])
with chart_col:
    st.line_chart(metric_series.set_index("Survey cycle"), y="Percentage", use_container_width=True)
with detail_col:
    st.markdown("**Year-by-year values**")
    display_series = metric_series.copy()
    display_series["Percentage"] = display_series["Percentage"].map(lambda x: f"{x:.0f}%" if pd.notna(x) else "Not reported")
    st.dataframe(display_series, use_container_width=True, hide_index=True)
if metric_series["Percentage"].notna().all():
    change = metric_series.iloc[-1]["Percentage"] - metric_series.iloc[0]["Percentage"]
    st.caption(f"Change from 2022 to 2026: {change:+.1f} percentage points. This is a descriptive change, not an explanation of cause.")
with st.expander("View all perception survey measures"):
    st.dataframe(perception,use_container_width=True,hide_index=True)

st.divider()
st.subheader("Grant cycle time by programme")
st.markdown('<div class="section-note">Median days from application received to funds disbursed · approximately 640 grants processed per year. Bars are grouped by financial year for direct comparison.</div>',unsafe_allow_html=True)
cycle_long = cycles.melt(id_vars=["Program area"], value_vars=["FY2023", "FY2024", "FY2025"], var_name="Financial year", value_name="Median days")
cycle_long["Median days"] = pd.to_numeric(cycle_long["Median days"], errors="coerce")
import altair as alt
cycle_chart = alt.Chart(cycle_long.dropna(subset=["Median days"])).mark_bar().encode(
    x=alt.X("Program area:N", title=None, axis=alt.Axis(labelAngle=-25, labelLimit=220)),
    xOffset=alt.XOffset("Financial year:N"),
    y=alt.Y("Median days:Q", title="Median days", scale=alt.Scale(zero=True)),
    color=alt.Color("Financial year:N", title="Financial year"),
    tooltip=[alt.Tooltip("Program area:N"), alt.Tooltip("Financial year:N"), alt.Tooltip("Median days:Q", format=".0f")]
).properties(height=380)
st.altair_chart(cycle_chart, use_container_width=True)

community=cycles.loc[cycles["Program area"].astype(str).str.contains("Community Health",case=False)]
if len(community):
    r=community.iloc[0]
    st.warning(f"Review point: Community Health rises from {r['FY2024']} days in FY2024 to {r['FY2025']} days in FY2025. The fact pack does not explain the cause; validate this with programme owners before drawing conclusions.")
with st.expander("View grant cycle source table"):
    st.dataframe(cycles,use_container_width=True,hide_index=True)

st.divider()
st.subheader("Decision load and organisational capacity")
left,right=st.columns(2)
with left:
    st.markdown("**Decision-making**")
    decision_rows=[]
    for _,r in decisions.iterrows(): decision_rows.append({"Measure":r.iloc[0],"Value":r.iloc[1]})
    st.dataframe(pd.DataFrame(decision_rows),use_container_width=True,hide_index=True)
with right:
    st.markdown("**Workforce**")
    workforce_rows=[]
    for _,r in workforce.iterrows(): workforce_rows.append({"Measure":r.iloc[0],"Value":r.iloc[1]})
    st.dataframe(pd.DataFrame(workforce_rows),use_container_width=True,hide_index=True)

st.divider()
st.subheader("What the baseline suggests to test")
items=[
 ("External experience", "Grantee satisfaction, ease of working with GNP and recommendation scores have all declined across the three survey cycles."),
 ("Internal experience", "Employee engagement and confidence that decisions happen at the right level have also declined."),
 ("Operational friction", "The all-programme median grant cycle time has increased from 97 to 108 days since FY2023; Community Health is a pronounced FY2025 exception."),
 ("Decision rights", "The fact pack reports seven approval signatures for grants above $100k, 19 days waiting for executive sign-off and approximately 85 items reaching the CEO each month."),
]
for title,body in items:
    with st.container(border=True):
        st.markdown(f"**{title}**")
        st.write(body)
st.caption("Source: GNP_fact_pack.xlsx · compiled by the engagement team from internal reporting, June 2026. Figures are as extracted and have not been audited. These are directional signals, not proof of causation.")
