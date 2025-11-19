import streamlit as st


# Initialize session_state variables safely
def init_session():
    if "user" not in st.session_state:
        st.session_state["user"] = None

    if "logged_in" not in st.session_state:
        st.session_state["logged_in"] = False


def set_user(user_dict):
    """Store logged in user"""
    st.session_state["user"] = user_dict
    st.session_state["logged_in"] = True


def get_user():
    """Return currently logged-in user or None"""
    if "user" not in st.session_state:
        return None
    return st.session_state["user"]


def logout():
    """Clear session and logout user"""
    st.session_state["user"] = None
    st.session_state["logged_in"] = False
