import streamlit as st
from utils.session import get_user, init_session
from backend.report_manager import ReportManager
from backend.auction_manager import AuctionManager
from backend.database import db

def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

st.set_page_config(page_title="Auction Results - SAMS", layout="wide")
load_css()
rm = ReportManager()
am = AuctionManager()


def main():
    init_session()
    user = get_user()

    if not user:
        st.error("Please login first.")
        st.stop()

    st.title("🏆 Auction Results")

    auction = am.get_latest_auction()

    if not auction:
        st.warning("No auction created yet.")
        st.stop()

    if auction["status"] != "ENDED":
        st.warning("Auction has not ended yet.")
        st.stop()

    st.subheader(f"Results for: **{auction['name']}**")

    st.divider()

    # -----------------------------------
    # TEAM-WISE RESULTS
    # -----------------------------------
    st.subheader("👑 Team-wise Summary")

    final_results = rm.get_final_results(auction["id"])

    for team in final_results:
        with st.expander(f"Team: {team['owner_name']}  |  Remaining Budget: ₹{team['remaining_budget']}  |  Total Spent: ₹{team['total_spent']}"):
            players = team["players"]

            if players:
                st.markdown("### Players Bought")
                st.table(players)

            else:
                st.info("No players purchased by this team.")

        st.divider()

  


    # -----------------------------------
    # UNSOLD PLAYERS
    # -----------------------------------
    st.subheader("❌ Unsold Players")

    unsold = rm.get_unsold_players()

    if unsold:
        st.table(unsold)
    else:
        st.info("All players were sold!")

    st.divider()

    # -----------------------------------
    # EXPORT RESULTS
    # -----------------------------------
    st.subheader("📤 Export Results")

    if st.button("Download CSV"):
        filepath = rm.export_results_csv(auction["id"])
        st.success(f"Results exported to {filepath}")

    st.info("CSV contains: owner, player name, role, sold price")

    st.divider()


if __name__ == "__main__":
    main()
