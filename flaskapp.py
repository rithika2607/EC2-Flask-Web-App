from flask import Flask, render_template, request, redirect, url_for, send_file
import sqlite3
import os

app = Flask(__name__)
DB_PATH = '/var/www/html/flaskapp/users.db'
UPLOAD_FOLDER = '/var/www/html/flaskapp/uploads'

# DB Setup
def get_db():
    conn = sqlite3.connect(DB_PATH)
    return conn

@app.route('/')
def index():
    return render_template('register.html')

@app.route('/register', methods=['POST'])
def register():
    un = request.form['username']
    pw = request.form['password']
    fn = request.form['firstname']
    ln = request.form['lastname']
    em = request.form['email']
    ad = request.form['address']
    
    conn = get_db()
    conn.execute("INSERT INTO users (un, pw, fn, ln, em, ad, wc) VALUES (?,?,?,?,?,?,?)", 
                 (un, pw, fn, ln, em, ad, 0))
    conn.commit()
    conn.close()
    # Redirect to upload page instead of profile
    return redirect(url_for('upload_page', username=un))

@app.route('/upload/<username>')
def upload_page(username):
    return render_template('upload.html', username=username)

@app.route('/process_upload/<username>', methods=['POST'])
def process_upload(username):
    file = request.files['limerick']
    word_count = 0
    if file:
        path = os.path.join(UPLOAD_FOLDER, 'Limerick.txt')
        file.save(path)
        with open(path, 'r') as f:
            word_count = len(f.read().split())
    
    conn = get_db()
    conn.execute("UPDATE users SET wc=? WHERE un=?", (word_count, username))
    conn.commit()
    conn.close()
    return redirect(url_for('profile', username=username))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        un, pw = request.form['username'], request.form['password']
        conn = get_db()
        user = conn.execute("SELECT * FROM users WHERE un=? AND pw=?", (un, pw)).fetchone()
        conn.close()
        if user: return redirect(url_for('profile', username=un))
    return render_template('login.html')

@app.route('/profile/<username>')
def profile(username):
    conn = get_db()
    user = conn.execute("SELECT * FROM users WHERE un=?", (username,)).fetchone()
    conn.close()
    return render_template('profile.html', user=user)

@app.route('/download')
def download():
    return send_file(os.path.join(UPLOAD_FOLDER, 'Limerick.txt'), as_attachment=True)

if __name__ == '__main__':
    app.run()
