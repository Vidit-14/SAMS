from backend.database import db


class AuctionManager:

    def create_auction(self, name, budget):
        db.execute("""
            INSERT INTO auctions(name, budget, status, current_player_index)
            VALUES (?, ?, ?, ?)
        """, (name, budget, "DRAFT", 0))
        return True

    def get_latest_auction(self):
        row = db.fetchone("""
            SELECT * FROM auctions ORDER BY id DESC LIMIT 1
        """)
        return dict(row) if row else None

    def start_auction(self, auction_id):
        db.execute("""
            UPDATE auctions
            SET status = 'LIVE'
            WHERE id = ?
        """, (auction_id,))
        return True

    def pause_auction(self, auction_id):
        db.execute("""
            UPDATE auctions
            SET status = 'PAUSED'
            WHERE id = ?
        """, (auction_id,))
        return True

    def end_auction(self, auction_id):
        db.execute("""
            UPDATE auctions
            SET status = 'ENDED'
            WHERE id = ?
        """, (auction_id,))
        return True

    def get_current_player(self, auction_id):
        auction = self.get_auction_by_id(auction_id)
        if not auction:
            return None

        index = auction["current_player_index"]
        rows = db.fetchall("SELECT * FROM players")

        if index < 0 or index >= len(rows):
            return None

        return dict(rows[index])

    def get_auction_by_id(self, auction_id):
        row = db.fetchone("SELECT * FROM auctions WHERE id = ?", (auction_id,))
        return dict(row) if row else None

    def move_to_next_player(self, auction_id):
        auction = self.get_auction_by_id(auction_id)
        if not auction:
            return None

        new_index = auction["current_player_index"] + 1

        total_players = db.fetchone("SELECT COUNT(*) as count FROM players")["count"]

        if new_index >= total_players:
            # auction ends automatically
            self.end_auction(auction_id)
            return False

        db.execute("""
            UPDATE auctions
            SET current_player_index = ?
            WHERE id = ?
        """, (new_index, auction_id))

        return True
