
from flask import Flask, render_template, jsonify, request
import sqlite3

app = Flask(__name__)

DATABASE = "team.db"


# Connect to database
def get_db():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


# Create table and sample members
def initialize_db():
    conn = get_db()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS members (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            role TEXT NOT NULL,
            available BOOLEAN NOT NULL DEFAULT 1
        )
    """)

    count = conn.execute(
        "SELECT COUNT(*) FROM members"
    ).fetchone()[0]

    if count == 0:
        members = [
            ("Swathi", "Python Developer", 1),
            ("Rahul", "Frontend Developer", 1),
            ("Priya", "Backend Developer", 0),
            ("Arjun", "UI Designer", 1),
            ("Sneha", "Tester", 0),
            ("Kiran", "Database Engineer", 1),
        ]

        conn.executemany(
            "INSERT INTO members (name, role, available) VALUES (?, ?, ?)",
            members
        )

    conn.commit()
    conn.close()


# Home page
@app.route("/")
def home():
    return render_template("index.html")


# Get all members
@app.route("/members", methods=["GET"])
def get_members():
    conn = get_db()

    members = conn.execute(
        "SELECT * FROM members ORDER BY id"
    ).fetchall()

    conn.close()

    return jsonify([dict(member) for member in members])


# Update member availability
@app.route("/members/<int:member_id>", methods=["PATCH"])
def update_member(member_id):
    data = request.get_json(silent=True)

    if not data or not isinstance(data.get("available"), bool):
        return jsonify({"error": "Invalid availability value"}), 400

    conn = get_db()

    member = conn.execute(
        "SELECT * FROM members WHERE id = ?",
        (member_id,)
    ).fetchone()

    if member is None:
        conn.close()
        return jsonify({"error": "Member not found"}), 404

    conn.execute(
        "UPDATE members SET available = ? WHERE id = ?",
        (int(data["available"]), member_id)
    )

    conn.commit()
    conn.close()

    return jsonify({
        "message": "Availability updated successfully",
        "id": member_id,
        "available": data["available"]
    })


if __name__ == "__main__":
    initialize_db()
    app.run(debug=True)
