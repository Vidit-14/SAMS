import pandas as pd
from backend.database import db


class ReportManager:

    def get_final_results(self, auction_id):
        """Return team-wise players and spending summary."""

        # Fetch all teams
        teams = db.fetchall("SELECT * FROM teams")
        teams = [dict(t) for t in teams]

        results = []

        for team in teams:
            team_id = team["id"]

            # Players owned
            owned_ids = (team["players_owned"] or "").strip(",")
            if owned_ids:
                owned_list = owned_ids.split(",")
                placeholders = ",".join("?" * len(owned_list))

                players = db.fetchall(
                    f"SELECT * FROM players WHERE id IN ({placeholders})",
                    tuple(owned_list),
                )
                players = [dict(p) for p in players]
            else:
                players = []

            # Calculate spending = sum of highest bid of owned players
            spending = 0
            for p in players:
                bid = db.fetchone(
                    "SELECT amount FROM bids WHERE player_id = ? ORDER BY amount DESC LIMIT 1",
                    (p["id"],),
                )
                if bid:
                    spending += bid["amount"]

            results.append({
                "team_id": team_id,
                "owner_name": team["owner_name"],
                "remaining_budget": team["budget"],
                "players": players,
                "total_spent": spending
            })

        return results

    def get_unsold_players(self):
        """Return a list of unsold players."""
        rows = db.fetchall("""
            SELECT * FROM players WHERE status = 'UNSOLD'
        """)
        return [dict(r) for r in rows]

    def generate_results_dataframe(self, auction_id):
        """Build a pandas dataframe of final results."""
        results = self.get_final_results(auction_id)

        rows = []

        for team in results:
            for p in team["players"]:
                rows.append({
                    "Owner": team["owner_name"],
                    "Player Name": p["name"],
                    "Role": p["role"],
                    "Sold Price": db.fetchone(
                        "SELECT amount FROM bids WHERE player_id = ? ORDER BY amount DESC LIMIT 1",
                        (p["id"],)
                    )["amount"]
                })

        df = pd.DataFrame(rows)
        return df

    def export_results_csv(self, auction_id, filepath="data/results.csv"):
        df = self.generate_results_dataframe(auction_id)
        df.to_csv(filepath, index=False)
        return filepath
