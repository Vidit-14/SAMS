import streamlit as st
from backend.auction_manager import AuctionManager
from backend.player_manager import PlayerManager
from backend.database import db
from utils.session import get_user, init_session

def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


st.set_page_config(page_title="Admin Dashboard - SAMS", layout="wide")
load_css()

am = AuctionManager()
pm = PlayerManager()


def main():
    init_session()

    user = get_user()
    if not user or user["role"] != "ADMIN":
        st.error("Access Denied. Admins only.")
        st.stop()

    st.title("🛠️ Admin Dashboard")

    st.markdown("Manage auctions, players, and teams from a single place.")

    auction = am.get_latest_auction()

    # -----------------------------------
    # CREATE AUCTION SECTION
    # -----------------------------------
    st.subheader("📦 Create Auction")

    with st.form("create_auction"):
        name = st.text_input("Auction Name")
        budget = st.number_input("Team Budget (per team)", min_value=0, step=100000)

        create_btn = st.form_submit_button("Create Auction")

    if create_btn:
        if name and budget > 0:
            am.create_auction(name, budget)
            st.success("Auction created successfully!")
            st.rerun()
        else:
            st.error("Please fill all fields.")


    # LOAD AUCTION AFTER CREATION
    auction = am.get_latest_auction()
    if not auction:
        st.warning("No auction created yet.")
        st.stop()

    st.info(f"**Current Auction:** {auction['name']}  \n"
            f"**Status:** {auction['status']}  \n"
            f"**Teams Budget:** ₹{auction['budget']}")

    st.divider()

    # -----------------------------------
    # ADD PLAYERS SECTION
    # -----------------------------------
    st.subheader("🎯 Add Players to Auction")

    with st.form("add_player"):
        p_name = st.text_input("Player Name")
        p_role = st.selectbox("Role", ["Batsman", "Bowler", "All-Rounder", "Wicket-Keeper"])
        p_price = st.number_input("Base Price", min_value=0, step=100000)

        add_player_btn = st.form_submit_button("Add Player")

    if add_player_btn:
        if p_name and p_price > 0:
            pm.add_player(p_name, p_role, p_price)
            st.success(f"Player '{p_name}' added.")
            st.rerun()
        else:
            st.error("Fill all fields.")


    st.markdown("### 📃 Current Players")
    players = pm.get_all_players()
    st.dataframe(players, use_container_width=True)


    st.divider()

    # -----------------------------------
    # ADD TEAMS SECTION
    # -----------------------------------
    st.subheader("👑 Register Team Owners")

    with st.form("add_team"):
        owner_name = st.text_input("Owner Username (must be registered user)")
        team_budget = auction["budget"]

        add_team_btn = st.form_submit_button("Add Team")

    if add_team_btn:
        user_row = db.fetchone("SELECT * FROM users WHERE name = ?", (owner_name,))
        if not user_row:
            st.error("User not found! Owner must register first.")
        else:
            # Prevent duplicate team
            exists = db.fetchone("SELECT * FROM teams WHERE owner_name = ?", (owner_name,))
            if exists:
                st.error("Team already exists for this owner.")

            else:
                db.execute("""
                    INSERT INTO teams(owner_name, budget, players_owned)
                    VALUES (?, ?, ?)
                """, (owner_name, team_budget, ""))

                st.success(f"Team registered for {owner_name}!")
                st.rerun()


    st.markdown("### 🧑‍🤝‍🧑 Registered Teams")
    teams = db.fetchall("SELECT * FROM teams")
    st.dataframe([dict(t) for t in teams], use_container_width=True)

    st.divider()

    # -----------------------------------
    # AUCTION CONTROLS
    # -----------------------------------
    st.subheader("🎬 Auction Controls")

    colA, colB, colC = st.columns(3)

    with colA:
        if st.button("▶ Start Auction"):
            am.start_auction(auction["id"])
            st.success("Auction Started!")
            st.rerun()

    with colB:
        if st.button("⏸ Pause Auction"):
            am.pause_auction(auction["id"])
            st.warning("Auction Paused.")
            st.rerun()

    with colC:
        if st.button("⛔ End Auction"):
            am.end_auction(auction["id"])
            st.error("Auction Ended.")
            st.rerun()

    st.info("Go to **Live Auction** page to monitor bidding.")


if __name__ == "__main__":
    main()
