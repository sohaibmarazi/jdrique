import streamlit as st

login_page = st.Page("pages/1_Login.py", title="Login")
member_page = st.Page("pages/2_Member_Dashboard.py", title="Member Dashboard")
admin_page = st.Page("pages/3_Admin_Dashboard.py", title="Admin Dashboard")
# Setup main navigation
pg = st.navigation([login_page, member_page, admin_page])
# Run page
pg.run()