from backend.database import db


class PlayerManager:

    def add_player(self, name, role, base_price):
        db.execute("""
            INSERT INTO players(name, role, base_price, status)
            VALUES (?, ?, ?, ?)
        """, (name, role, base_price, "UNSOLD"))
        return True

    def get_all_players(self):
        rows = db.fetchall("SELECT * FROM players")
        return [dict(row) for row in rows]

    def search_players(self, search_term):
        rows = db.fetchall("""
            SELECT * FROM players
            WHERE LOWER(name) LIKE ?
        """, (f"%{search_term.lower()}%",))
        return [dict(row) for row in rows]

    def filter_players(self, role=None, max_price=None, status=None):
        query = "SELECT * FROM players WHERE 1=1"
        params = []

        if role:
            query += " AND role = ?"
            params.append(role)

        if max_price:
            query += " AND base_price <= ?"
            params.append(max_price)

        if status:
            query += " AND status = ?"
            params.append(status)

        rows = db.fetchall(query, tuple(params))
        return [dict(row) for row in rows]

    def update_player_status(self, player_id, status):
        db.execute("""
            UPDATE players
            SET status = ?
            WHERE id = ?
        """, (status, player_id))
        return True
