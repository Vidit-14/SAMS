import streamlit as st
from backend.user_manager import UserManager
from utils.session import set_user, init_session

def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.set_page_config(page_title="Login - SAMS")
load_css()

um = UserManager()


def main():
    init_session()

    st.title("🔐 Login to SAMS")

    st.markdown("Enter your credentials to continue.")

    with st.form("login_form"):
        name = st.text_input("Username")
        password = st.text_input("Password", type="password")

        submit = st.form_submit_button("Login")

    if submit:
        try:
            user = um.login_user(name, password)
            set_user(user)
            st.success(f"Welcome back, {user['name']}!")

            # Redirect automatically based on role
            if user["role"] == "ADMIN":
                st.switch_page("pages/Admin_Dashboard.py")
            elif user["role"] == "OWNER":
                st.switch_page("pages/Owner_Dashboard.py")
            else:
                st.switch_page("pages/Live_Auction.py")

        except Exception as e:
            st.error(str(e))


if __name__ == "__main__":
    main()
