from flask import Flask, render_template, request, redirect, session, url_for
import sqlite3
from predictor import predict_career

app = Flask(__name__)
app.secret_key = 'secret123'

# --- Database setup ---
def init_db():
    conn = sqlite3.connect('database.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

# --- Routes ---

@app.route('/', methods=['GET'])
def index():
    return redirect(url_for('login'))

# Signup route
@app.route('/signup', methods=['GET', 'POST'])
def signup():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            return "All fields are required."

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        try:
            c.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
            conn.commit()
            conn.close()
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            conn.close()
            return "⚠️ Username already exists. Try another."
    return render_template('signup.html')

# Login route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        conn = sqlite3.connect('database.db')
        c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username=? AND password=?", (username, password))
        user = c.fetchone()
        conn.close()

        if user:
            session['user'] = user[1]
            return redirect(url_for('dashboard'))
        else:
            return "❌ Invalid username or password."
    return render_template('login.html')

# Dashboard route
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user' not in session:
        return redirect(url_for('login'))

    career = None
    if request.method == 'POST':
        interest = request.form.get('interest')
        skills = request.form.get('skills')
        aptitude = request.form.get('aptitude')

        if not interest or not skills or not aptitude:
            return "⚠️ All fields are required."

        user_input = f"{interest} {skills} {aptitude}"
        career = predict_career(user_input)

    return render_template('dashboard.html', user=session['user'], career=career)

# Logout route
@app.route('/logout', methods=['GET'])

def logout():
    session.pop('user', None)
    return redirect(url_for('login'))

# --- Run App ---
if __name__ == "__main__":
    app.run(debug=True, use_reloader=False)

