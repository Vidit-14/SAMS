import streamlit as st
from utils.session import get_user, init_session
from backend.player_manager import PlayerManager
import pandas as pd

st.set_page_config(page_title="Player List - SAMS", layout="wide")

pm = PlayerManager()


# Load custom CSS
def load_css():
    with open("assets/styles.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)


def badge_html(status):
    status_lower = status.lower()
    return f"<span class='badge badge-{status_lower}'>{status}</span>"


def main():
    init_session()
    load_css()

    user = get_user()
    if not user:
        st.error("Please log in first.")
        st.stop()

    st.markdown("<h1>📋 Player List</h1>", unsafe_allow_html=True)
    st.markdown("View, search, and filter players available in the auction.", unsafe_allow_html=True)

    st.markdown("<div class='card'>", unsafe_allow_html=True)

    # FETCH ALL PLAYERS ONCE
    all_players = pm.get_all_players()

    # AUTOCOMPLETE SEARCH
    player_names = [""] + [p["name"] for p in all_players]
    search_name = st.selectbox("🔍 Search Player by Name", player_names)

    col1, col2, col3 = st.columns(3)

    with col1:
        role = st.selectbox("Filter by Role", ["All", "Batsman", "Bowler", "All-Rounder", "Wicket-Keeper"])

    with col2:
        max_price = st.number_input("Max Base Price", min_value=0, step=100000, value=0)

    with col3:
        status = st.selectbox("Status", ["All", "UNSOLD", "SOLD"])

    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<br>", unsafe_allow_html=True)

    # ----------------------------
    # APPLY FILTERS
    # ----------------------------
    players = all_players

    # SEARCH
    if search_name:
        players = [p for p in players if p["name"] == search_name]

    # ROLE
    if role != "All":
        players = [p for p in players if p["role"] == role]

    # MAX PRICE
    if max_price > 0:
        players = [p for p in players if p["base_price"] <= max_price]

    # STATUS
    if status != "All":
        players = [p for p in players if p["status"] == status]

    # ----------------------------
    # DISPLAY RESULTS
    # ----------------------------
    st.markdown("<div class='card'>", unsafe_allow_html=True)
    st.subheader("Player Results")

    if players:
        # Add badges for status
        df = pd.DataFrame(players)
        df["status"] = df["status"].apply(badge_html)

        # Render HTML table with status colors
        st.markdown(df.to_html(escape=False), unsafe_allow_html=True)
    else:
        st.warning("No players match your filters.")

    st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
