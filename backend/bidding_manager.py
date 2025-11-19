from backend.database import db
from backend.auction_manager import AuctionManager
from backend.player_manager import PlayerManager


class BiddingManager:

    def __init__(self):
        self.auction_manager = AuctionManager()
        self.player_manager = PlayerManager()

    def get_highest_bid(self, player_id):
        row = db.fetchone("""
            SELECT * FROM bids
            WHERE player_id = ?
            ORDER BY amount DESC
            LIMIT 1
        """, (player_id,))
        return dict(row) if row else None

    def validate_bid(self, auction_id, player_id, owner_id, amount):
        # Check auction status
        auction = self.auction_manager.get_auction_by_id(auction_id)
        if auction["status"] != "LIVE":
            return False, "Auction is not live."

        # Check player status
        player = db.fetchone("SELECT * FROM players WHERE id = ?", (player_id,))
        if not player:
            return False, "Player not found."

        if player["status"] != "UNSOLD":
            return False, "Player already sold."

        # Check owner balance
        owner = db.fetchone("SELECT * FROM teams WHERE id = ?", (owner_id,))
        if not owner:
            return False, "Owner/team not found."

        balance = owner["budget"]
        if amount > balance:
            return False, "Insufficient budget."

        # Check current highest bid
        highest = self.get_highest_bid(player_id)
        if highest and amount <= highest["amount"]:
            return False, "Bid must be higher than current bid."

        return True, "Valid bid."

    def place_bid(self, auction_id, player_id, owner_id, amount):
        valid, message = self.validate_bid(auction_id, player_id, owner_id, amount)
        if not valid:
            return False, message

        # Insert bid
        db.execute("""
            INSERT INTO bids(player_id, owner_id, amount)
            VALUES (?, ?, ?)
        """, (player_id, owner_id, amount))

        return True, "Bid placed successfully."

    def finalize_player_sale(self, player_id):
        highest = self.get_highest_bid(player_id)
        if not highest:
            return None  # player UNSOLD

        # Mark player SOLD
        db.execute("""
            UPDATE players SET status = 'SOLD' WHERE id = ?
        """, (player_id,))

        # Deduct owner budget
        db.execute("""
            UPDATE teams
            SET budget = budget - ?
            WHERE id = ?
        """, (highest["amount"], highest["owner_id"]))

        # Add player to owner's team
        owner = db.fetchone("SELECT * FROM teams WHERE id = ?", (highest["owner_id"],))
        owned = owner["players_owned"] or ""

        new_owned = owned + f"{player_id},"

        db.execute("""
            UPDATE teams
            SET players_owned = ?
            WHERE id = ?
        """, (new_owned, highest["owner_id"]))

        return highest  # return winner details
