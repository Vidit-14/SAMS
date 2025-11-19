import streamlit as st
from utils.session import init_session, logout, get_user

st.set_page_config(
    page_title="SAMS - Sports Auction Management System",
    page_icon="🏏",
    layout="wide"
)


def main():
    # init session state
    init_session()

    # sidebar
    st.sidebar.title("🏏 SAMS Navigation")

    user = get_user()

    # ---------------------------
    # BEFORE LOGIN
    # ---------------------------
    if not user:
        st.sidebar.info("Please login or register to continue.")

        choice = st.sidebar.radio(
            "Go to:",
            ["Home", "Login", "Register"]
        )

        if choice == "Home":
            show_home()

        elif choice == "Login":
            st.switch_page("pages/Login.py")

        elif choice == "Register":
            st.switch_page("pages/Register.py")

        return  # stop further loading

    # ---------------------------
    # AFTER LOGIN — ROLE BASED MENU
    # ---------------------------
    st.sidebar.success(f"Logged in as: {user['name']} ({user['role']})")

    menu_items = ["Home"]

    if user["role"] == "ADMIN":
        menu_items += ["Admin Dashboard", "Player List", "Live Auction", "Results"]

    elif user["role"] == "OWNER":
        menu_items += ["Owner Dashboard", "Live Auction", "Player List", "Results"]

    elif user["role"] == "VIEWER":
        menu_items += ["Live Auction", "Player List", "Results"]

    menu_items += ["Logout"]

    choice = st.sidebar.radio("Go to:", menu_items)

    # ROUTING
    if choice == "Home":
        show_home()

    elif choice == "Admin Dashboard":
        st.switch_page("pages/Admin_Dashboard.py")

    elif choice == "Owner Dashboard":
        st.switch_page("pages/Owner_Dashboard.py")

    elif choice == "Player List":
        st.switch_page("pages/Player_List.py")

    elif choice == "Live Auction":
        st.switch_page("pages/Live_Auction.py")

    elif choice == "Results":
        st.switch_page("pages/Results.py")

    elif choice == "Logout":
        logout()
        st.experimental_rerun()


# ---------------------------
# HOME PAGE BLOCK
# ---------------------------
def show_home():
    st.title("🏆 Sports Auction Management System")
    st.subheader("Welcome to the SAMS Platform")

    st.markdown("""
        This platform allows **Admins**, **Team Owners**, and **Viewers**  
        to participate in a real-time sports auction.

        ### 🔥 Features
        - Real-time bidding  
        - Team budgets & player stats  
        - Timer-based auction flow  
        - Role-based dashboards  
        - Final auction results & reports  

        Use the navigation menu to get started!
    """)


if __name__ == "__main__":
    main()
