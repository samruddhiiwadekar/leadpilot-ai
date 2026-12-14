import pandas as pd
import plotly.express as px
import streamlit as st

from core import db, scoring

st.set_page_config(page_title="Scoring · LeadPilot AI", page_icon="🎯", layout="wide")
db.init_db()
st.title("🎯 AI Lead Scoring")
st.caption("A machine learning model predicts how likely each lead is to convert.")

c1, c2 = st.columns(2)
if c1.button("1. Train model"):
    with st.spinner("Training Logistic Regression and Random Forest..."):
        scoring.train()
    st.success("Model trained and saved.")
if c2.button("2. Score all leads"):
    try:
        n = scoring.score_all()
        st.success(f"Scored {n} leads.")
    except FileNotFoundError as e:
        st.error(str(e))

metrics = scoring.load_metrics()
if metrics:
    st.subheader("Model performance")
    m1, m2, m3 = st.columns(3)
    m1.metric("Best model", metrics["best_model"])
    for col, (name, acc) in zip((m2, m3), metrics["accuracies"].items()):
        col.metric(f"{name} accuracy", f"{acc * 100:.1f}%")
    st.caption(f"Trained on {metrics['train_rows']} rows, tested on {metrics['test_rows']} "
               f"({metrics['data_type']} data).")

    left, right = st.columns(2)
    imp = pd.Series(metrics["importance"]).sort_values()
    left.plotly_chart(
        px.bar(x=imp.values, y=imp.index, orientation="h",
               title="Why leads get their score (feature importance)",
               labels={"x": "Importance", "y": ""}),
        use_container_width=True)
    cm = metrics["confusion_matrix"]
    right.plotly_chart(
        px.imshow(cm, text_auto=True, title="Confusion matrix",
                  x=["Predicted: No", "Predicted: Yes"],
                  y=["Actual: No", "Actual: Yes"]),
        use_container_width=True)

df = db.get_leads()
scored = df.dropna(subset=["score"])
if not scored.empty:
    st.subheader("Scored leads")
    counts = scored["label"].value_counts()
    k1, k2, k3 = st.columns(3)
    k1.metric("🔥 Hot", int(counts.get("Hot", 0)))
    k2.metric("🌤 Warm", int(counts.get("Warm", 0)))
    k3.metric("❄️ Cold", int(counts.get("Cold", 0)))
    st.dataframe(
        scored.sort_values("score", ascending=False)[
            ["id", "name", "source", "budget", "website_minutes",
             "emails_opened", "stage", "score", "label"]],
        use_container_width=True, hide_index=True)
elif metrics:
    st.info("Model is ready. Click 'Score all leads'.")