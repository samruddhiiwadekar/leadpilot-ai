import streamlit as st

from core.llm import generate
from core.prompts import campaign_prompt, content_prompt, followup_prompt, social_prompt

st.set_page_config(page_title="Marketing Studio · LeadPilot AI", page_icon="✍️", layout="wide")
st.title("✍️ Marketing Studio")
st.caption("AI tools that write follow-ups, content, social calendars and campaigns.")


def show_result(key: str, filename: str):
    if key in st.session_state:
        text = st.session_state[key]
        st.markdown(text)
        st.download_button("⬇️ Download as .txt", text, file_name=filename, key=f"dl_{key}")


tab_follow, tab_content, tab_social, tab_campaign = st.tabs(
    ["📨 Follow-up", "📝 Content", "📅 Social planner", "🎯 Campaign"])

# ---------- Follow-up ----------
with tab_follow:
    st.subheader("AI follow-up assistant")
    st.caption("Strategy changes with the lead's AI score: Hot = call script, Warm = nurture, Cold = re-engage.")

    lead = None
    try:
        from core import db

        db.init_db()
        leads_df = db.get_leads()
        if not leads_df.empty:
            names = [f"{r['name']} (#{r['id']})" for _, r in leads_df.iterrows()]
            choice = st.selectbox("Choose a lead", names)
            lead = leads_df.iloc[names.index(choice)].to_dict()
            if lead.get("label"):
                st.write(f"AI score: **{lead['score']}** ({lead['label']})")
            else:
                st.warning("This lead is not scored yet. Open Scoring and click 'Score all leads'.")
    except Exception:
        pass

    if lead is None:
        st.info("No leads found, so enter one manually.")
        a, b = st.columns(2)
        lead = {"name": a.text_input("Lead name", "Priya Sharma"),
                "source": b.selectbox("Source", ["Website", "Referral", "Instagram", "LinkedIn"]),
                "budget": a.number_input("Budget (₹)", 0, step=1000, value=25000),
                "stage": b.selectbox("Stage", ["New", "Contacted", "Qualified"]),
                "label": a.selectbox("Score label", ["Hot", "Warm", "Cold"])}

    a, b, c = st.columns(3)
    channel = a.selectbox("Channel", ["Email", "WhatsApp"])
    tone = b.selectbox("Tone", ["Friendly", "Professional", "Persuasive"], key="f_tone")
    business = c.text_input("Your business", "a coaching institute")

    if st.button("Generate follow-up"):
        with st.spinner("Writing your message..."):
            st.session_state["followup"] = generate(followup_prompt(lead, channel, tone, business))
    show_result("followup", "followup.txt")

# ---------- Content ----------
with tab_content:
    st.subheader("Content marketing assistant")
    product = st.text_area("Describe your product or service",
                           "Online coding classes for school students")
    a, b, c = st.columns(3)
    ctype = a.selectbox("Content type", ["Blog post", "LinkedIn post", "Instagram caption", "Ad copy"])
    audience = b.text_input("Target audience", "Parents of students aged 12-16")
    ctone = c.selectbox("Tone", ["Friendly", "Professional", "Inspirational", "Humorous"], key="c_tone")
    if st.button("Generate content"):
        with st.spinner("Writing..."):
            st.session_state["content"] = generate(content_prompt(product, ctype, audience, ctone))
    show_result("content", "content.txt")

# ---------- Social planner ----------
with tab_social:
    st.subheader("Social media planner")
    sbiz = st.text_input("Your business", "A local fitness studio")
    goal = st.text_input("Main goal", "Get 50 new trial signups this month")
    a, b = st.columns(2)
    days = a.selectbox("Calendar length", [7, 14, 30])
    platforms = b.multiselect("Platforms", ["Instagram", "LinkedIn", "Facebook", "YouTube Shorts", "X"],
                              default=["Instagram", "LinkedIn"])
    if st.button("Generate calendar"):
        if not platforms:
            st.error("Pick at least one platform.")
        else:
            with st.spinner("Planning your calendar..."):
                st.session_state["social"] = generate(social_prompt(sbiz, goal, days, platforms))
    show_result("social", "social_calendar.txt")

# ---------- Campaign ----------
with tab_campaign:
    st.subheader("Marketing campaign generator")
    cprod = st.text_area("Product or service", "Premium home-cooked tiffin delivery service", key="cprod")
    a, b = st.columns(2)
    cgoal = a.text_input("Campaign goal", "Acquire 200 new subscribers")
    cbudget = b.number_input("Total budget (₹)", min_value=1000, value=50000, step=5000)
    caud = a.text_input("Target audience", "Working professionals aged 22-35 in Pune")
    cdur = b.selectbox("Duration", ["2 weeks", "1 month", "3 months"])
    if st.button("Generate campaign"):
        with st.spinner("Building your campaign..."):
            st.session_state["campaign"] = generate(campaign_prompt(cprod, cgoal, int(cbudget), caud, cdur))
    show_result("campaign", "campaign.txt")