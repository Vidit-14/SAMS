import streamlit as st
from utils.session import get_user, init_session
from backend.database import db
from backend.auction_manager import AuctionManager
from backend.player_manager import PlayerManager

def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.set_page_config(page_title="Owner Dashboard - SAMS", layout="wide")
load_css()

am = AuctionManager()
pm = PlayerManager()


def main():
    init_session()

    user = get_user()

    if not user:
        st.error("Please log in first.")
        st.stop()

    if user["role"] != "OWNER":
        st.error("Access Denied. Only Owners can access this page.")
        st.stop()

    st.title(f"👑 Owner Dashboard — {user['name']}")

    # -----------------------------------
    # FETCH OWNER TEAM DETAILS
    # -----------------------------------
    team = db.fetchone("SELECT * FROM teams WHERE owner_name = ?", (user["name"],))

    if not team:
        st.warning("No team linked to this owner. Contact admin to assign a team.")
        st.stop()

    team = dict(team)
    st.subheader("💰 Team Summary")

    col1, col2 = st.columns(2)

    with col1:
        st.write(f"**Owner:** {team['owner_name']}")
        st.write(f"**Budget Remaining:** ₹{team['budget']}")

    with col2:
        # players_owned stored as "1,2,5,"
        ids = (team["players_owned"] or "").strip(",")
        owned_count = len(ids.split(",")) if ids else 0
        st.write(f"**Players Bought:** {owned_count}")

    st.divider()

    # -----------------------------------
    # SHOW LIST OF PLAYERS OWNED
    # -----------------------------------
    st.subheader("📋 Players Purchased")

    if ids:
        id_list = ids.split(",")
        placeholders = ",".join("?" * len(id_list))

        players = db.fetchall(
            f"SELECT * FROM players WHERE id IN ({placeholders})",
            tuple(id_list),
        )
        players = [dict(p) for p in players]

        st.dataframe(players, use_container_width=True)
    else:
        st.info("No players purchased yet.")

    st.divider()

    # -----------------------------------
    # AUCTION STATUS + QUICK NAV
    # -----------------------------------
    st.subheader("🎯 Auction Status")

    auction = am.get_latest_auction()

    if not auction:
        st.warning("No auction created yet.")
        st.stop()

    st.write(f"**Auction Name:** {auction['name']}")
    st.write(f"**Status:** {auction['status']}")

    if auction["status"] == "LIVE":
        st.success("Auction is LIVE! Join Bidding Now.")
        if st.button("Go to Live Auction 🔥"):
            st.switch_page("pages/Live_Auction.py")

    elif auction["status"] == "PAUSED":
        st.warning("Auction is paused. Wait for admin to resume.")
    elif auction["status"] == "ENDED":
        st.info("Auction has ended. Check your final results.")
        if st.button("View Results"):
            st.switch_page("pages/Results.py")

    st.divider()


if __name__ == "__main__":
    main()
