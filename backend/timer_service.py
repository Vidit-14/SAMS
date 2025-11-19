import time
from backend.database import db
from backend.auction_manager import AuctionManager
from backend.bidding_manager import BiddingManager


class TimerService:

    def __init__(self):
        self.auction_manager = AuctionManager()
        self.bidding_manager = BiddingManager()

        # Create table if not exists
        db.execute("""
            CREATE TABLE IF NOT EXISTS timers (
                player_id INTEGER PRIMARY KEY,
                start_time REAL,
                duration INTEGER
            )
        """)

    def start_timer(self, player_id, duration=30):
        # overwrite or insert timer
        db.execute("""
            INSERT OR REPLACE INTO timers(player_id, start_time, duration)
            VALUES (?, ?, ?)
        """, (player_id, time.time(), duration))

    def get_remaining_time(self, player_id):
        row = db.fetchone("""
            SELECT * FROM timers WHERE player_id = ?
        """, (player_id,))

        if not row:
            return None  # No timer started

        elapsed = time.time() - row["start_time"]
        remaining = row["duration"] - elapsed

        return max(0, int(remaining))

    def is_timer_expired(self, player_id):
        remaining = self.get_remaining_time(player_id)
        return remaining == 0

    def expire_and_finalize(self, auction_id, player_id):
        """Called when timer reaches 0."""
        winner = self.bidding_manager.finalize_player_sale(player_id)

        # move to next player
        self.auction_manager.move_to_next_player(auction_id)

        # delete timer
        db.execute("DELETE FROM timers WHERE player_id = ?", (player_id,))

        return winner
