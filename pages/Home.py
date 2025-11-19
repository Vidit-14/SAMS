import streamlit as st
from utils.session import get_user, init_session
from backend.auction_manager import AuctionManager

def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


st.set_page_config(page_title="Home - SAMS", layout="wide")
load_css()


am = AuctionManager()

def main():
    init_session()
    user = get_user()

    st.title("🏏 Sports Auction Management System")
    st.markdown("#### A real-time, interactive platform for managing sports auctions.")

    st.divider()

    # -----------------------------------
    # SHOW AUCTION STATUS (for everyone)
    # -----------------------------------
    st.subheader("📢 Current Auction Status")

    auction = am.get_latest_auction()

    if not auction:
        st.warning("No auction has been created yet.")
    else:
        st.info(f"**Auction Name:** {auction['name']}")
        st.info(f"**Status:** {auction['status']}")

        if auction["status"] == "LIVE":
            st.success("The auction is currently LIVE!")
        elif auction["status"] == "PAUSED":
            st.warning("The auction is temporarily paused.")
        elif auction["status"] == "ENDED":
            st.error("The auction has ended.")
        else:
            st.info("The auction is created but not started.")

    st.divider()

    # -----------------------------------
    # ROLE-BASED QUICK ACTIONS
    # -----------------------------------
    st.subheader("🚀 Quick Actions")

    if not user:
        st.warning("You're not logged in.")
        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔐 Login"):
                st.switch_page("pages/Login.py")
        with col2:
            if st.button("📝 Register"):
                st.switch_page("pages/Register.py")
        st.stop()

    # If logged in:
    st.success(f"Welcome, **{user['name']}**! Role: **{user['role']}**")

    role = user["role"]

    col1, col2, col3 = st.columns(3)

    if role == "ADMIN":
        with col1:
            if st.button("🛠 Admin Dashboard"):
                st.switch_page("pages/Admin_Dashboard.py")

        with col2:
            if st.button("📋 Player List"):
                st.switch_page("pages/Player_List.py")

        with col3:
            if st.button("🔥 Live Auction"):
                st.switch_page("pages/Live_Auction.py")

    elif role == "OWNER":
        with col1:
            if st.button("👑 Owner Dashboard"):
                st.switch_page("pages/Owner_Dashboard.py")

        with col2:
            if st.button("📋 Player List"):
                st.switch_page("pages/Player_List.py")

        with col3:
            if st.button("🔥 Join Live Auction"):
                st.switch_page("pages/Live_Auction.py")

    elif role == "VIEWER":
        with col1:
            if st.button("🔥 Watch Live Auction"):
                st.switch_page("pages/Live_Auction.py")

        with col2:
            if st.button("📋 Player List"):
                st.switch_page("pages/Player_List.py")

        with col3:
            if st.button("🏆 View Results"):
                st.switch_page("pages/Results.py")

    st.divider()

    # -----------------------------------
    # FEATURES SECTION
    # -----------------------------------
    st.subheader("✨ Platform Features")

    st.markdown("""
    - **Real-Time Bidding** with countdown timers  
    - **Team Budget Management** for owners  
    - **Admin Controls** for creating and managing auctions  
    - **Live Leaderboards & Results**  
    - **Role-Based Access** (Admin / Owner / Viewer)  
    - **Player Search & Filtering**  
    """)

    st.info("Use the sidebar navigation to explore more.")


if __name__ == "__main__":
    main()
