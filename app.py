from flask import Flask, render_template, request, redirect, url_for
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'

# Ensure uploads folder exists
if not os.path.exists(app.config['UPLOAD_FOLDER']):
    os.makedirs(app.config['UPLOAD_FOLDER'])

# Initialize Database
def init_db():
    conn = sqlite3.connect('poems.db')
    c = conn.cursor()
    c.execute('''
        CREATE TABLE IF NOT EXISTS poems (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            author TEXT NOT NULL,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            image TEXT
        )
    ''')
    conn.commit()
    conn.close()

init_db()

@app.route('/')
def index():
    conn = sqlite3.connect('poems.db')
    c = conn.cursor()
    c.execute("SELECT * FROM poems ORDER BY id DESC LIMIT 1")  # Featured poem
    featured = c.fetchone()
    conn.close()
    return render_template('index.html', featured=featured)

@app.route('/gallery')
def gallery():
    conn = sqlite3.connect('poems.db')
    c = conn.cursor()
    c.execute("SELECT * FROM poems ORDER BY id DESC")
    poems = c.fetchall()
    conn.close()
    return render_template('gallery.html', poems=poems)

@app.route('/submit', methods=['GET', 'POST'])
def submit():
    if request.method == 'POST':
        author = request.form['author']
        title = request.form['title']
        content = request.form['poem']

        image_file = request.files['image']
        image_filename = None
        if image_file and image_file.filename != '':
            image_filename = secure_filename(image_file.filename)
            image_file.save(os.path.join(app.config['UPLOAD_FOLDER'], image_filename))

        conn = sqlite3.connect('poems.db')
        c = conn.cursor()
        c.execute("INSERT INTO poems (author, title, content, image) VALUES (?, ?, ?, ?)",
                  (author, title, content, image_filename))
        conn.commit()
        conn.close()
        return redirect(url_for('gallery'))

    return render_template('submit.html')

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))