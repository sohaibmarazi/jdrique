import os
import streamlit as st
from datetime import date
import time
from streamlit_cookies_manager import EncryptedCookieManager
from models import DatabaseManager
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
if st.session_state.get('role') != 'member':
    st.error("Access Denied. Members only.")
    st.stop()


def show_member_dashboard():
    userid = st.session_state['userid']
    name = st.session_state['name']
    today_str = date.today().isoformat()

    st.header(f"Welcome, {name}")
    # Checks database for duties assigned to the current day
    st.subheader("Today's Status")
    todays_duty = db_manager.getdutyfordate(userid, date.today())

    if todays_duty:
        location = todays_duty[0]
        task_description = todays_duty[1]

        st.info(f" **Location:** {location}\n\n **Task:** {task_description}")

        if db_manager.checkattendanceexists(userid, today_str):
            st.success("Attendance already marked for today.")
        else:
            if st.button("Mark Present", type="primary", use_container_width=True):
                db_manager.markattendance(userid, today_str, "present")
                st.rerun()
    else:
        st.info("No duty assigned for today. Enjoy your day!")
    # Excuse Note Submission Form
    with st.expander("Submit an Excuse Note"):
        with st.form("excuse_form"):
            selected_date = st.date_input("Date")
            reason_text = st.text_area("Reason for absence/issue")

            if st.form_submit_button("Submit Note"):
                # Handles return value to check for duplicates
                if reason_text:
                    if db_manager.submitexcusenote(userid, selected_date.isoformat(), reason_text):
                        st.success("Excuse note submitted successfully.")
                    else:
                        st.warning("You have already submitted an excuse note for this date.")
                else:
                    st.warning("Please fill in the box with your excuse.")

    st.subheader("Attendance History")
    history = db_manager.getuserhistory(userid)
    # Displays a table of past attendance records
    if history:
        table_data = []
        for record in history:
            date_val = record[0]
            status_val = record[1].capitalize()
            excuse_status = record[2]

            if excuse_status:
                status_val += f" ({excuse_status.capitalize()})"

            table_data.append({
                "Date": date_val,
                "Status": status_val
            })
        st.dataframe(table_data, use_container_width=True)
    else:
        st.write("No history found.")

    st.markdown("---")
    # Logout
    if st.button("Logout"):
        auth_manager.deleteauthcookie()
        time.sleep(.5)
        st.switch_page("pages/1_Login.py")


if __name__ == "__main__":
    show_member_dashboard()