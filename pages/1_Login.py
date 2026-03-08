import os
import streamlit as st
from streamlit_cookies_manager import EncryptedCookieManager
from models import DatabaseManager
from auth import AuthManager
cookies = EncryptedCookieManager(
    prefix="myapp/",
    password=os.environ.get("COOKIES_PASSWORD", "My secret password"),
)

if not cookies.ready():
    st.stop()

db_manager = DatabaseManager()
auth_manager = AuthManager()
auth_manager.setcookiemanager(cookies)


def show_login_page():
    # If user is already logged in, redirect them to their respective dashboard
    if st.session_state.get('loggedin'):
        role = st.session_state.get('role')
        if role == 'admin':
            st.switch_page("pages/3_Admin_Dashboard.py")
        else:
            st.switch_page("pages/2_Member_Dashboard.py")

    st.header("Login")
    # Recieves username, password, and remember me preference
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        remember_me = st.checkbox("Remember Me")

        submit_button = st.form_submit_button("Sign In")

        if submit_button:
            user = db_manager.authuser(username, password)

            if user:
                userid, name, role = user
                st.session_state['loggedin'] = True
                st.session_state['userid'] = userid
                st.session_state['name'] = name
                st.session_state['role'] = role

                auth_manager.createauthcookie(userid, username, name, role, remember_me)

                st.success(f"Welcome back, {name}!")
                st.rerun()
            else:
                st.error("Invalid Username or Password.")


if __name__ == "__main__":
    show_login_page()