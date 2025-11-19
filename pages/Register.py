import streamlit as st
from backend.user_manager import UserManager
from utils.session import init_session

def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.set_page_config(page_title="Register - SAMS")
load_css()
um = UserManager()


def main():
    init_session()

    st.title("📝 Register for SAMS")

    st.markdown("Create an account to participate in the Sports Auction.")

    with st.form("register_form"):
        name = st.text_input("Username")
        password = st.text_input("Password", type="password")
        role = st.selectbox("Select Role", ["OWNER", "VIEWER", "ADMIN"])

        submit = st.form_submit_button("Register")

    if submit:
        if not name or not password:
            st.error("All fields are required.")
            return

        try:
            um.register_user(name, password, role)
            st.success("Registration successful! You can now log in.")
            st.info("Redirecting to Login page...")
            st.switch_page("pages/Login.py")

        except Exception as e:
            st.error(str(e))


if __name__ == "__main__":
    main()
