import streamlit as st
import time

from backend.auction_manager import AuctionManager
from backend.bidding_manager import BiddingManager
from backend.timer_service import TimerService
from backend.player_manager import PlayerManager
from backend.database import db
from utils.session import get_user


# Load CSS
def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


st.set_page_config(page_title="Live Auction", layout="wide")
load_css()

auction_manager = AuctionManager()
bidding_manager = BiddingManager()
timer_service = TimerService()
player_manager = PlayerManager()


# 🚀 DEPLOYMENT-SAFE AUTO REFRESH (no external package)
# Forces page to rerun every second by updating query params
st.query_params.update({"t": str(int(time.time()))})



# -----------------------------
# CHECK LOGIN
# -----------------------------
user = get_user()
if not user:
    st.error("Please log in first!")
    st.stop()


# -----------------------------
# FETCH AUCTION
# -----------------------------
auction = auction_manager.get_latest_auction()

if not auction or auction["status"] == "DRAFT":
    st.warning("Auction has not started yet.")
    st.stop()

if auction["status"] == "ENDED":
    st.success("Auction Ended! Check Results Page.")
    st.stop()


st.title("🎯 Live Auction Room")


# -----------------------------
# FETCH CURRENT PLAYER
# -----------------------------
current_player = auction_manager.get_current_player(auction["id"])

if not current_player:
    st.info("No active player. Auction might be completed.")
    st.stop()

player_id = current_player["id"]


# ============================================================
# LEFT SECTION — PLAYER DETAILS
# ============================================================
left, mid, right = st.columns([2, 2, 2])

with left:
    st.subheader("Current Player")
    st.write(f"**Name:** {current_player['name']}")
    st.write(f"**Role:** {current_player['role']}")
    st.write(f"**Base Price:** ₹{current_player['base_price']}")
    st.write(f"**Status:** {current_player['status']}")


# ============================================================
# CENTER — TIMER
# ============================================================
remaining = timer_service.get_remaining_time(player_id)

with mid:
    st.subheader("⏳ Timer")

    if remaining is None:
        st.warning("Timer not started yet.")
    else:
        progress = max(0.01, remaining / 30)
        st.progress(progress)
        st.write(f"**Time Left:** {remaining} sec")


# ============================================================
# RIGHT — HIGHEST BID
# ============================================================
highest_bid = bidding_manager.get_highest_bid(player_id)

with right:
    st.subheader("🏆 Highest Bid")

    if highest_bid:
        st.success(f"₹{highest_bid['amount']} by Owner #{highest_bid['owner_id']}")
    else:
        st.info("No bids yet.")


# ============================================================
# TIMER EXPIRED HANDLING
# ============================================================
if remaining == 0:
    winner = timer_service.expire_and_finalize(auction["id"], player_id)

    if winner:
        st.success(f"Player SOLD for ₹{winner['amount']} to Owner #{winner['owner_id']}")
    else:
        st.warning("No bids. Player UNSOLD.")

    st.rerun()


# ============================================================
# OWNER BIDDING SECTION
# ============================================================
if user["role"] == "OWNER":

    st.divider()
    st.subheader("💰 Place Your Bid")

    owner_row = db.fetchone(
        "SELECT * FROM teams WHERE owner_name = ?", (user["name"],)
    )

    if not owner_row:
        st.error("You are not registered as a team owner.")
        st.stop()

    owner_id = owner_row["id"]
    owner_budget = owner_row["budget"]

    st.write(f"**Your Budget:** ₹{owner_budget}")

    bid_amount = st.number_input("Enter Bid Amount", min_value=0, step=50000)

    if st.button("Place Bid"):
        ok, msg = bidding_manager.place_bid(
            auction["id"], player_id, owner_id, bid_amount
        )

        if ok:
            st.success(msg)
        else:
            st.error(msg)

        st.rerun()


# ============================================================
# ADMIN CONTROLS
# ============================================================
if user["role"] == "ADMIN":
    st.divider()
    st.subheader("🛠 Admin Controls")

    if st.button("Start Timer (30s)"):
        timer_service.start_timer(player_id, duration=30)
        st.success("Timer started!")
        st.rerun()

    if st.button("Skip Player"):
        timer_service.expire_and_finalize(auction["id"], player_id)
        st.warning("Player skipped.")
        st.rerun()
