import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from core import db

st.set_page_config(page_title="Analytics · LeadPilot AI", page_icon="📈", layout="wide")
db.init_db()
st.title("📈 Business Analytics Dashboard")
st.caption("A live view of your pipeline, lead sources and AI lead scores.")

df = db.get_leads()
if df.empty:
    st.info("No leads yet. Go to Leads → Import CSV → Load 40 demo leads.")
    st.stop()

# ---------- KPI cards ----------
total = len(df)
won = int((df["stage"] == "Won").sum())
conversion = won / total * 100
scored = df.dropna(subset=["score"])
hot = int((df["label"] == "Hot").sum())
avg_score = scored["score"].mean() if not scored.empty else 0
pipeline_value = df[df["stage"].isin(["New", "Contacted", "Qualified"])]["budget"].sum()

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total leads", total)
k2.metric("Conversion rate", f"{conversion:.1f}%")
k3.metric("Hot leads", hot)
k4.metric("Avg AI score", f"{avg_score:.0f}")
k5.metric("Open pipeline", f"₹{pipeline_value:,.0f}")

st.divider()

# ---------- Row 1: funnel + sources ----------
c1, c2 = st.columns(2)

order = ["New", "Contacted", "Qualified", "Won"]
counts = [int((df["stage"] == s).sum()) for s in order]
fig_funnel = go.Figure(go.Funnel(y=order, x=counts, textinfo="value+percent initial"))
fig_funnel.update_layout(title="Sales funnel")
c1.plotly_chart(fig_funnel, use_container_width=True)

src = df["source"].value_counts().reset_index()
src.columns = ["source", "leads"]
c2.plotly_chart(
    px.pie(src, names="source", values="leads", hole=0.45, title="Where leads come from"),
    use_container_width=True)

# ---------- Row 2: score histogram + conversion by source ----------
c3, c4 = st.columns(2)

if scored.empty:
    c3.info("Scores not available yet. Open Scoring, train the model, and click 'Score all leads'.")
else:
    c3.plotly_chart(
        px.histogram(scored, x="score", nbins=10, color="label",
                     color_discrete_map={"Hot": "#e4572e", "Warm": "#f3a712", "Cold": "#4c8bf5"},
                     title="AI lead score distribution"),
        use_container_width=True)

by_src = df.groupby("source").agg(
    leads=("id", "count"),
    won=("stage", lambda s: (s == "Won").sum())).reset_index()
by_src["conversion_%"] = (by_src["won"] / by_src["leads"] * 100).round(1)
c4.plotly_chart(
    px.bar(by_src.sort_values("conversion_%"), x="conversion_%", y="source",
           orientation="h", title="Conversion rate by source (%)"),
    use_container_width=True)

# ---------- Row 3: stage vs budget + priority list ----------
c5, c6 = st.columns(2)
budget_stage = df.groupby("stage")["budget"].sum().reindex(db.STAGES).reset_index()
c5.plotly_chart(
    px.bar(budget_stage, x="stage", y="budget", title="Total budget by stage (₹)"),
    use_container_width=True)

c6.subheader("🔥 Top leads to contact now")
if scored.empty:
    c6.info("Score your leads to see priorities.")
else:
    todo = scored[scored["stage"].isin(["New", "Contacted", "Qualified"])]
    c6.dataframe(
        todo.sort_values("score", ascending=False).head(8)[
            ["name", "source", "stage", "score", "label"]],
        use_container_width=True, hide_index=True)