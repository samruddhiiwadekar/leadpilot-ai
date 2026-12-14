import pandas as pd
import streamlit as st

from core import db

st.set_page_config(page_title="Leads · LeadPilot AI", page_icon="📋", layout="wide")
db.init_db()

st.title("📋 Lead Management")

tab_add, tab_import, tab_table = st.tabs(["➕ Add lead", "📥 Import CSV", "📊 All leads"])

# ---------- Add lead ----------
with tab_add:
    with st.form("add_lead", clear_on_submit=True):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name *")
        email = c2.text_input("Email")
        phone = c1.text_input("Phone")
        source = c2.selectbox("Source", db.SOURCES)
        budget = c1.number_input("Budget (₹)", min_value=0, step=1000)
        company_size = c2.number_input("Company size", min_value=1, step=1)
        website_minutes = c1.number_input("Minutes spent on website", min_value=0.0, step=1.0)
        emails_opened = c2.number_input("Emails opened", min_value=0, step=1)
        submitted = st.form_submit_button("Add lead")
    if submitted:
        if not name.strip():
            st.error("Name is required.")
        else:
            db.add_lead(name.strip(), email, phone, source, budget,
                        company_size, website_minutes, emails_opened)
            st.success(f"Added {name}.")

# ---------- Import CSV ----------
with tab_import:
    st.write("Upload a CSV. Only **name** is required. Optional columns: "
             "`email, phone, source, budget, company_size, website_minutes, emails_opened, stage`.")
    file = st.file_uploader("Choose a CSV file", type="csv")
    if file is not None:
        df_up = pd.read_csv(file)
        st.dataframe(df_up.head(10), use_container_width=True)
        if st.button("Import these leads"):
            try:
                n = db.import_csv(df_up)
                st.success(f"Imported {n} leads.")
            except ValueError as e:
                st.error(str(e))
    st.divider()
    if st.button("Load 40 demo leads"):
        db.seed_demo(40)
        st.success("Demo leads loaded. Check the 'All leads' tab.")

# ---------- All leads ----------
with tab_table:
    df = db.get_leads()
    if df.empty:
        st.info("No leads yet. Add one, import a CSV, or load demo leads.")
    else:
        f1, f2 = st.columns([2, 1])
        search = f1.text_input("Search by name or email")
        stages = f2.multiselect("Filter by stage", db.STAGES, default=db.STAGES)

        view = df[df["stage"].isin(stages)]
        if search:
            mask = (view["name"].str.contains(search, case=False, na=False)
                    | view["email"].str.contains(search, case=False, na=False))
            view = view[mask]

        view = view.copy()
        view["delete"] = False
        edited = st.data_editor(
            view,
            use_container_width=True,
            hide_index=True,
            disabled=[c for c in view.columns if c not in ("stage", "delete")],
            column_config={
                "stage": st.column_config.SelectboxColumn("stage", options=db.STAGES),
                "delete": st.column_config.CheckboxColumn("delete"),
            },
            key="lead_editor",
        )
        if st.button("Save changes"):
            to_delete = edited.loc[edited["delete"], "id"].tolist()
            kept = edited[~edited["delete"]]
            changed = kept[kept["stage"].values != view.loc[kept.index, "stage"].values]
            db.update_stages(dict(zip(changed["id"], changed["stage"])))
            db.delete_leads(to_delete)
            st.success("Saved.")
            st.rerun()