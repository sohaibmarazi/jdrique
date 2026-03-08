import os
import streamlit as st
import pandas as pd
from streamlit_cookies_manager import EncryptedCookieManager
from models import DatabaseManager
import time
from auth import AuthManager

# Setup Cookie Manager
cookies = EncryptedCookieManager(
    prefix="myapp/",
    password=os.environ.get("COOKIES_PASSWORD", "My secret password"),
)

if not cookies.ready():
    st.stop()

db_manager = DatabaseManager()
auth_manager = AuthManager()
auth_manager.setcookiemanager(cookies)
# Check auto login via cookie if session not set
if not st.session_state.get('loggedin'):
    if not auth_manager.autologin(db_manager):
        st.switch_page("pages/1_Login.py")
# Security Check
if st.session_state.get('role') != 'admin':
    st.error("Access Denied. Admins only.")
    st.stop()


def show_admin_dashboard():
    st.header("Admin Dashboard")
    # Create tabs for different admin functions
    tab_attendance, tab_excuses, tab_members, tab_duties = st.tabs([
        "Attendance Log",
        "Excuse Notes",
        "Manage Members",
        "Duty Assignments"
    ])
    # Views all attendance records
    with tab_attendance:
        st.subheader("Daily Attendance Log")
        records = db_manager.getallattendancerecords()

        record_data = []
        for r in records:
            record_data.append({
                "Name": r[0],
                "Date": r[1],
                "Status": r[2]
            })

        st.dataframe(record_data, use_container_width=True)
    # Manage pending excuses and view history
    with tab_excuses:
        st.subheader("Pending Approvals")
        pending_notes = db_manager.getpendingexcuses()

        if not pending_notes:
            st.info("No pending excuse notes.")
        else:
            for note in pending_notes:
                note_id = note[0]
                userid = note[1]
                reason = note[2]
                note_date = note[3]
                name = db_manager.getusername(userid)

                with st.container(border=True):
                    col_info, col_act = st.columns([3, 1])
                    with col_info:
                        st.markdown(f"**{name}** requesting for **{note_date}**")
                        st.caption(f"Reason: {reason}")
                    with col_act:
                        if st.button("Approve", key=f"app_{note_id}", type="primary", use_container_width=True):
                            db_manager.acceptnote(note_id, 'approved')
                            st.rerun()
                        if st.button("Reject", key=f"rej_{note_id}", use_container_width=True):
                            db_manager.acceptnote(note_id, 'rejected')
                            st.rerun()

        st.divider()
        # History of all excuse notes
        st.subheader("Excuse Note History")

        all_notes = db_manager.getallexcusenotes()

        if all_notes:
            history_data = []
            for note in all_notes:
                history_data.append({
                    "Member": note[1],
                    "Target Date": note[2],
                    "Reason": note[3],
                    "Status": note[4].upper(),
                    "Submitted At": note[5]
                })

            df_history = pd.DataFrame(history_data)

            st.dataframe(
                df_history,
                use_container_width=True,
                column_config={
                    "Submitted At": st.column_config.DatetimeColumn(format="D MMM YYYY, h:mm a"),
                    "Status": st.column_config.TextColumn(
                        "Status",
                        help="Current status of the request",
                        validate="^(APPROVED|REJECTED|PENDING)$"
                    )
                }
            )
        else:
            st.info("No excuse note history found.")
    # Add new users or delete existing ones
    with tab_members:
        st.subheader("Add New Member")
        with st.form("add_user_form"):
            col1, col2, col3 = st.columns(3)
            with col1:
                new_username = st.text_input("Username")
            with col2:
                new_password = st.text_input("Password", type="password")
            with col3:
                new_name = st.text_input("Full Name")

            new_role = st.selectbox("Role", ["member", "admin"])

            if st.form_submit_button("Create User"):
                if db_manager.adduser(new_username, new_password, new_name, new_role):
                    st.success("User added successfully.")
                else:
                    st.error("Error: Username might already exist.")
        # List existing users
        st.subheader("Existing Users")
        users = db_manager.getallusers()

        user_list = []
        for u in users:
            user_list.append({
                "ID": u[0],
                "Username": u[1],
                "Name": u[2],
                "Role": u[3]
            })
        st.dataframe(user_list, use_container_width=True)
        # UI for Deleting a User
        st.subheader("Delete User")
        user_map = {f"{u[2]} ({u[1]})": u[0] for u in users}

        if user_map:
            selected_user_label = st.selectbox("Select User to Delete", list(user_map.keys()))
            if st.button("Delete Selected User", type="primary"):
                if db_manager.deleteuser(user_map[selected_user_label]):
                    st.success("User deleted.")
                    st.rerun()
                else:
                    st.error("Error deleting user.")
    # Assign locations and tasks to members for specific days
    with tab_duties:
        days = {0: "Monday", 1: "Tuesday", 2: "Wednesday", 3: "Thursday", 4: "Friday"}

        st.subheader("Assign New Duty")
        with st.form("assign_duty_form"):
            current_users = db_manager.getallusers()
            member_users = [u for u in current_users if u[3] == 'member']
            user_options = {u[2]: u[0] for u in member_users}

            if user_options:
                selected_name = st.selectbox("Member", list(user_options.keys()))
                location = st.text_input("Location")
                description = st.text_input("Task Description")
                selected_day = st.selectbox("Day of Week", list(days.keys()),
                                            format_func=lambda x: days[x])

                if st.form_submit_button("Assign Duty"):
                    selected_userid = user_options[selected_name]
                    if db_manager.addduty(selected_userid, location, description, selected_day):
                        st.success("Duty assigned successfully.")
                        st.rerun()
                    else:
                        st.error("Error: Duty might already exist for this user on this day.")
            else:
                st.warning("No members found.")
                st.form_submit_button("Assign Duty", disabled=True)
        # List current duties
        st.subheader("Current Assignments")
        duties = db_manager.getallduties()

        if duties:
            duty_data = []
            for d in duties:
                duty_data.append({
                    "Member": d[1],
                    "Location": d[2],
                    "Task": d[3],
                    "Day": days.get(d[4], "Unknown")
                })

            st.dataframe(duty_data, use_container_width=True)

            st.subheader("Remove Duty")
            duty_map = {f"{d[1]} - {days.get(d[4])}": d[0] for d in duties}

            selected_duty_label = st.selectbox("Select Duty to Remove", list(duty_map.keys()))

            if st.button("Delete Duty"):
                db_manager.deleteduty(duty_map[selected_duty_label])
                st.rerun()
        else:
            st.info("No duties assigned yet.")

    st.markdown("---")
    # Logout
    if st.button("Logout"):
        auth_manager.deleteauthcookie()
        time.sleep(.5)
        st.switch_page("pages/1_Login.py")


if __name__ == "__main__":
    show_admin_dashboard()