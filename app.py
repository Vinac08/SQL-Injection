from flask import Flask, request, render_template, redirect, url_for
import sqlite3
import os

app = Flask(__name__)

# ---------- Database Setup (Runs once) ----------
def init_db():
    if not os.path.exists('database.db'):
        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        cursor.execute('''CREATE TABLE users (username TEXT, password TEXT)''')
        cursor.execute("INSERT INTO users VALUES ('admin', 'admin123')")
        cursor.execute("INSERT INTO users VALUES ('test', 'test123')")
        conn.commit()
        conn.close()

# ---------- Vulnerable Login (SQL Injection Possible) ----------
@app.route('/login-vulnerable', methods=['GET', 'POST'])
def login_vulnerable():
    message = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()

        # VULNERABLE: Raw string formatting (unsafe)
        query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
        print("DEBUG SQL:", query)  # You can remove this later
        cursor.execute(query)
        user = cursor.fetchone()
        conn.close()

        if user:
            message = f"Welcome, {username}! (Vulnerable Login)"
        else:
            message = "Login failed!"

    return render_template('login.html', method='Vulnerable', message=message)

# ---------- Secure Login (Safe Query with Parameters) ----------
@app.route('/login-secure', methods=['GET', 'POST'])
def login_secure():
    message = ''
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        conn = sqlite3.connect('database.db')
        cursor = conn.cursor()
        # SECURE: Parameterized query (safe)
        cursor.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password))
        user = cursor.fetchone()
        conn.close()

        if user:
            message = f"Welcome, {username}! (Secure Login)"
        else:
            message = "Login failed!"

    return render_template('login.html', method='Secure', message=message)

# ---------- Home Redirect ----------
@app.route('/')
def home():
    return redirect(url_for('login_vulnerable'))

# ---------- Run App ----------
if __name__ == '__main__':
    init_db()
    app.run(debug=True)
