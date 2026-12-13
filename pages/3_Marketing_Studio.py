import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import streamlit as st

from core.llm import generate
from core.prompts import followup_prompt

st.set_page_config(page_title="Marketing Studio · LeadPilot AI", page_icon="✍️", layout="wide")
st.title("✍️ Marketing Studio")

tab_follow, tab_content, tab_social, tab_campaign = st.tabs(
    ["📨 Follow-up", "📝 Content", "📅 Social planner", "🎯 Campaign"]
)

# ---------- Follow-up ----------
with tab_follow:
    st.subheader("AI follow-up assistant")

    lead = None
    try:
        from core import db  # Person 1's file; available after git pull

        db.init_db()
        leads_df = db.get_leads()
        if not leads_df.empty:
            names = [f"{r['name']} (#{r['id']})" for _, r in leads_df.iterrows()]
            choice = st.selectbox("Choose a lead", names)
            lead = leads_df.iloc[names.index(choice)].to_dict()
    except Exception:
        pass

    if lead is None:
        st.info("No leads found yet, so enter a lead manually to test.")
        c1, c2 = st.columns(2)
        lead = {
            "name": c1.text_input("Lead name", "Priya Sharma"),
            "source": c2.selectbox("Source", ["Website", "Referral", "Instagram", "LinkedIn"]),
            "budget": c1.number_input("Budget (₹)", 0, step=1000, value=25000),
            "stage": c2.selectbox("Stage", ["New", "Contacted", "Qualified"]),
            "label": c1.selectbox("Score label", ["Hot", "Warm", "Cold"]),
        }

    c1, c2, c3 = st.columns(3)
    channel = c1.selectbox("Channel", ["Email", "WhatsApp"])
    tone = c2.selectbox("Tone", ["Friendly", "Professional", "Persuasive"])
    business = c3.text_input("Your business", "a coaching institute")

    if st.button("Generate follow-up"):
        with st.spinner("Writing your message..."):
            st.session_state["followup_text"] = generate(
                followup_prompt(lead, channel, tone, business)
            )
    if "followup_text" in st.session_state:
        st.text_area("Generated message", st.session_state["followup_text"], height=300)

# ---------- Placeholders (build tomorrow) ----------
with tab_content:
    st.info("Coming Monday: blog, social post and ad copy generator.")
with tab_social:
    st.info("Coming Monday: 7 or 30 day content calendar.")
with tab_campaign:
    st.info("Coming Monday: full campaign generator.")