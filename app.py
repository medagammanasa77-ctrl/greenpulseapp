import streamlit as st
import pandas as pd
import os
import time

# ------------------ App Setup ------------------
st.set_page_config(page_title="GreenPulse", page_icon="🌿", layout="wide")

# ------------------ File & Folder Setup ------------------
file_path = "issues.csv"
photo_folder = "photos"
os.makedirs(photo_folder, exist_ok=True)

if not os.path.exists(file_path):
    pd.DataFrame(columns=["ReportID","Issue","Description","Location","Category","Photo","Status"]).to_csv(file_path, index=False)

# ------------------ Tabs ------------------
tab1, tab2 = st.tabs(["Citizen Reporter 🌿", "Municipal Dashboard 🏛"])

# ------------------ Citizen Reporter ------------------
with tab1:
    st.title("GreenPulse 🌿\nReport a Civic Issue")

    issue = st.selectbox("Select Issue Type", ["Garbage / Waste","Road / Pavement","Water / Sewage","Streetlight / Lighting","Greenery / Trees","Pollution / Noise","Traffic / Safety","Public Amenities","Other"])
    description = st.text_area("Description of the issue")
    location = st.text_input("Location (area / landmark)")
    category = st.selectbox("Category", ["Overflowing Bins","Potholes","Broken Sidewalks","Water Leakage","Streetlight Not Working","Noise Complaint","Air Pollution","Other"])
    uploaded_file = st.file_uploader("Upload Photo (optional)", type=["jpg","jpeg","png"])

    photo_path = ""
    if uploaded_file is not None:
        filename = f"{int(time.time())}_{uploaded_file.name}"
        photo_path = os.path.join(photo_folder, filename)
        with open(photo_path,"wb") as f:
            f.write(uploaded_file.getbuffer())
        st.image(photo_path, caption="Uploaded Photo", use_container_width=True)

    status = "Pending"

    if st.button("Submit Issue"):
        if not issue or not description or not location:
            st.warning("⚠ Fill Issue, Description, and Location")
        else:
            report_id = f"RPT{int(time.time())}"
            new_data = pd.DataFrame([[report_id, issue, description, location, category, photo_path, status]],
                                    columns=["ReportID","Issue","Description","Location","Category","Photo","Status"])
            new_data.to_csv(file_path, mode="a", header=False, index=False)
            st.success(f"✅ Issue submitted! Your Report ID: {report_id}")
            st.balloons()

# ------------------ Municipal Dashboard ------------------
with tab2:
    st.title("Municipal Dashboard 🏛")

    if os.path.exists(file_path):
        df = pd.read_csv(file_path)

        st.subheader("📋 Filter & View Issues")
        filter_issue = st.selectbox("Filter by Issue Type", ["All"] + df['Issue'].unique().tolist())
        filter_status = st.selectbox("Filter by Status", ["All"] + df['Status'].unique().tolist())

        filtered_df = df.copy()
        if filter_issue != "All":
            filtered_df = filtered_df[filtered_df['Issue'] == filter_issue]
        if filter_status != "All":
            filtered_df = filtered_df[filtered_df['Status'] == filter_status]

        st.dataframe(filtered_df)

        st.subheader("🔄 Update Issue Status")
        if not df.empty:
            issue_types = df['Issue'].unique().tolist()
            selected_issue = st.selectbox("Select Issue Type to Update", issue_types, key="update_issue")

            locations_for_issue = df[df['Issue'] == selected_issue]['Location'].tolist()
            selected_location = st.selectbox("Select Location", locations_for_issue, key="update_location")

            new_status = st.selectbox("Select New Status", ["Pending", "In Progress", "Resolved"], key="new_status")

            if st.button("Update Status"):
                df.loc[(df['Issue'] == selected_issue) & (df['Location'] == selected_location), "Status"] = new_status
                df.to_csv(file_path, index=False)
                st.success(f"✅ Status updated for '{selected_issue}' at '{selected_location}'!")
        else:
            st.info("No issues reported yet.")
    else:
        st.warning("No issues reported yet!")