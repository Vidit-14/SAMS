from backend.database import db
from utils.hashing import hash_password, verify_password


class UserManager:

    def register_user(self, name, password, role):
        existing = db.fetchone(
            "SELECT * FROM users WHERE name = ?", (name,)
        )

        if existing:
            raise Exception("User already exists.")

        hashed_pw = hash_password(password)

        db.execute("""
            INSERT INTO users(name, password, role)
            VALUES (?, ?, ?)
        """, (name, hashed_pw, role))

        return True

    def login_user(self, name, password):
        user = db.fetchone(
            "SELECT * FROM users WHERE name = ?", (name,)
        )

        if not user:
            raise Exception("User not found.")

        if not verify_password(password, user["password"]):
            raise Exception("Invalid password.")

        # Return a dict instead of sqlite Row
        return {
            "id": user["id"],
            "name": user["name"],
            "role": user["role"]
        }

    def get_user(self, name):
        user = db.fetchone(
            "SELECT * FROM users WHERE name = ?", (name,)
        )
        return dict(user) if user else None
