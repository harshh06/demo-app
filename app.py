# app.py — INTENTIONALLY BUGGY for demo purposes
from flask import Flask, request, jsonify
import sqlite3

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("users.db")
    return conn

# BUG 1 — SQL Injection (Security agent catches this)
@app.route("/search")
def search_user():
    email = request.args.get("email")
    conn = get_db()
    cursor = conn.cursor()
    # Directly interpolating user input into SQL query
    query = "SELECT * FROM users WHERE email = '" + email + "'"
    cursor.execute(query)
    result = cursor.fetchall()
    return jsonify(result)

# BUG 2 — N+1 Query Loop (Performance agent catches this)
@app.route("/users/posts")
def get_users_with_posts():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name FROM users")
    users = cursor.fetchall()
    
    result = []
    for user in users:
        # Hitting the DB inside a loop — classic N+1
        cursor.execute("SELECT * FROM posts WHERE user_id = " + str(user[0]))
        posts = cursor.fetchall()
        result.append({"user": user, "posts": posts})
    
    return jsonify(result)

# BUG 3 — No error handling, no input validation (Quality agent catches this)
@app.route("/users/<user_id>/delete", methods=["DELETE"])
def delete_user(user_id):
    conn = get_db()
    cursor = conn.cursor()
    # No auth check, no validation, no try/except, no confirmation
    cursor.execute("DELETE FROM users WHERE id = " + user_id)
    conn.commit()
    return jsonify({"deleted": user_id})

@app.route("/users")
def get_users():
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT id, name, email FROM users")
    users = cursor.fetchall()
    conn.close()
    return jsonify(users)

if __name__ == "__main__":
    app.run(debug=True)  # debug=True in production is also a flag