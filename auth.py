import json
import streamlit as st
from streamlit_cookies_manager import EncryptedCookieManager

class AuthManager:
    # Sets the cookie manager instance to be used by this class
    def setcookiemanager(self, cookie_manager: EncryptedCookieManager):
        self.cookies = cookie_manager
    # Creates an encrypted cookie with user details if 'Remember Me' was selected
    def createauthcookie(self, userid, username, name, role, rememberme):
        if not rememberme:
            return True

        user_data = {
            'userid': userid,
            'username': username,
            'name': name,
            'role': role,
            'rememberme': rememberme,
        }

        self.cookies['authdata'] = json.dumps(user_data)
        self.cookies.save()
        return True
    # Checks if a valid auth cookie exists to login automatically
    def autologin(self, db_manager):
        if not self.cookies or 'authdata' not in self.cookies:
            return False
        cookiestring = self.cookies['authdata']
        if not cookiestring:
            return False
        authdata = json.loads(cookiestring)
        if authdata == "":
            return False
        else:
            st.session_state['loggedin'] = True
            st.session_state['userid'] = authdata['userid']
            st.session_state['username'] = authdata['username']
            st.session_state['name'] = authdata['name']
            st.session_state['role'] = authdata['role']
            return True
    # Logs the user out by clearing cookie and session state
    def deleteauthcookie(self):
        self.cookies['authdata'] = ""
        self.cookies.save()
        st.session_state.clear()