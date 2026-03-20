from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from datetime import datetime
import hashlib

app = Flask(__name__)
app.secret_key = 'antigravity-blog-secret-2024'

DB_PATH = 'blog.db'

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with get_db() as conn:
        conn.executescript('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                content TEXT NOT NULL,
                author_id INTEGER NOT NULL,
                category TEXT DEFAULT 'General',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (author_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS comments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                author_id INTEGER NOT NULL,
                content TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (post_id) REFERENCES posts(id),
                FOREIGN KEY (author_id) REFERENCES users(id)
            );
            CREATE TABLE IF NOT EXISTS likes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                UNIQUE(post_id, user_id),
                FOREIGN KEY (post_id) REFERENCES posts(id),
                FOREIGN KEY (user_id) REFERENCES users(id)
            );
        ''')
        count = conn.execute('SELECT COUNT(*) FROM users').fetchone()[0]
        if count == 0:
            pw = hashlib.sha256('admin123'.encode()).hexdigest()
            conn.execute("INSERT INTO users (username, password, email) VALUES ('admin', ?, 'admin@gravity.io')", (pw,))
            conn.execute("INSERT INTO users (username, password, email) VALUES ('cosmonaut', ?, 'cosmonaut@gravity.io')", (pw,))
            uid = conn.execute("SELECT id FROM users WHERE username='admin'").fetchone()[0]
            uid2 = conn.execute("SELECT id FROM users WHERE username='cosmonaut'").fetchone()[0]
            posts = [
                (uid, 'Welcome to Antigravity Blog', 'The universe is vast and we are floating through it, weightless. This blog defies conventions, defies gravity, defies the ordinary. Dive in and let your thoughts soar beyond the stratosphere.', 'Philosophy'),
                (uid, 'The Art of Zero-G Writing', 'When you remove gravity from your prose, words float freely. Ideas orbit each other in unexpected patterns. This is the art of writing without constraints — pure thought in motion.', 'Writing'),
                (uid2, 'Orbital Mechanics of Ideas', 'Every great idea has its own gravitational pull. Small concepts orbit larger ones. Breakthrough thoughts escape the intellectual gravity well entirely and venture into unknown space.', 'Science'),
                (uid2, 'Floating Through Code', 'Programming in zero gravity means your bugs float up to meet you. No more hiding under the desk — every issue surfaces eventually. Embrace the chaos of weightless debugging.', 'Technology'),
                (uid, 'Stars as Punctuation', 'What if every period in your writing was a star? What if commas were moons and exclamation marks were supernovas? Rethink the symbols that anchor your thoughts.', 'Creative'),
            ]
            for p in posts:
                conn.execute("INSERT INTO posts (author_id, title, content, category) VALUES (?, ?, ?, ?)", p)
        conn.commit()

def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()

@app.route('/')
def index():
    db = get_db()
    posts = db.execute('''
        SELECT p.*, u.username,
               (SELECT COUNT(*) FROM comments WHERE post_id=p.id) as comment_count,
               (SELECT COUNT(*) FROM likes WHERE post_id=p.id) as like_count
        FROM posts p JOIN users u ON p.author_id=u.id
        ORDER BY p.created_at DESC
    ''').fetchall()
    return render_template('index.html', posts=posts)

@app.route('/post/<int:post_id>')
def post(post_id):
    db = get_db()
    post = db.execute('''
        SELECT p.*, u.username,
               (SELECT COUNT(*) FROM likes WHERE post_id=p.id) as like_count
        FROM posts p JOIN users u ON p.author_id=u.id WHERE p.id=?
    ''', (post_id,)).fetchone()
    if not post:
        return redirect(url_for('index'))
    comments = db.execute('''
        SELECT c.*, u.username FROM comments c JOIN users u ON c.author_id=u.id
        WHERE c.post_id=? ORDER BY c.created_at ASC
    ''', (post_id,)).fetchall()
    user_liked = False
    if 'user_id' in session:
        user_liked = db.execute('SELECT 1 FROM likes WHERE post_id=? AND user_id=?',
                                (post_id, session['user_id'])).fetchone() is not None
    return render_template('post.html', post=post, comments=comments, user_liked=user_liked)

@app.route('/post/<int:post_id>/comment', methods=['POST'])
def add_comment(post_id):
    if 'user_id' not in session:
        flash('Login to comment.', 'error')
        return redirect(url_for('post', post_id=post_id))
    content = request.form.get('content', '').strip()
    if not content:
        flash('Comment cannot be empty.', 'error')
        return redirect(url_for('post', post_id=post_id))
    db = get_db()
    db.execute('INSERT INTO comments (post_id, author_id, content) VALUES (?, ?, ?)',
               (post_id, session['user_id'], content))
    db.commit()
    return redirect(url_for('post', post_id=post_id))

@app.route('/post/<int:post_id>/like', methods=['POST'])
def like_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    db = get_db()
    try:
        db.execute('INSERT INTO likes (post_id, user_id) VALUES (?, ?)', (post_id, session['user_id']))
        db.commit()
    except sqlite3.IntegrityError:
        db.execute('DELETE FROM likes WHERE post_id=? AND user_id=?', (post_id, session['user_id']))
        db.commit()
    return redirect(url_for('post', post_id=post_id))

@app.route('/new', methods=['GET', 'POST'])
def new_post():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        category = request.form.get('category', 'General')
        if not title or not content:
            flash('Title and content are required.', 'error')
            return render_template('new_post.html')
        db = get_db()
        db.execute('INSERT INTO posts (title, content, author_id, category) VALUES (?, ?, ?, ?)',
                   (title, content, session['user_id'], category))
        db.commit()
        flash('Post launched into orbit!', 'success')
        return redirect(url_for('index'))
    return render_template('new_post.html')

@app.route('/edit/<int:post_id>', methods=['GET', 'POST'])
def edit_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    db = get_db()
    post = db.execute('SELECT * FROM posts WHERE id=?', (post_id,)).fetchone()
    if not post or post['author_id'] != session['user_id']:
        return redirect(url_for('index'))
    if request.method == 'POST':
        title = request.form.get('title', '').strip()
        content = request.form.get('content', '').strip()
        category = request.form.get('category', 'General')
        db.execute('UPDATE posts SET title=?, content=?, category=?, updated_at=? WHERE id=?',
                   (title, content, category, datetime.now(), post_id))
        db.commit()
        flash('Post updated!', 'success')
        return redirect(url_for('post', post_id=post_id))
    return render_template('edit_post.html', post=post)

@app.route('/delete/<int:post_id>', methods=['POST'])
def delete_post(post_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    db = get_db()
    post = db.execute('SELECT * FROM posts WHERE id=?', (post_id,)).fetchone()
    if post and post['author_id'] == session['user_id']:
        db.execute('DELETE FROM comments WHERE post_id=?', (post_id,))
        db.execute('DELETE FROM likes WHERE post_id=?', (post_id,))
        db.execute('DELETE FROM posts WHERE id=?', (post_id,))
        db.commit()
        flash('Post deleted.', 'success')
    return redirect(url_for('index'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        email = request.form.get('email', '').strip()
        password = request.form.get('password', '')
        if not username or not email or not password:
            flash('All fields are required.', 'error')
            return render_template('register.html')
        db = get_db()
        try:
            db.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)',
                       (username, email, hash_password(password)))
            db.commit()
            flash('Account created! Please login.', 'success')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists.', 'error')
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '')
        db = get_db()
        user = db.execute('SELECT * FROM users WHERE username=? AND password=?',
                          (username, hash_password(password))).fetchone()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            flash(f'Welcome back, {username}!', 'success')
            return redirect(url_for('index'))
        flash('Invalid credentials.', 'error')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

@app.route('/category/<cat>')
def category(cat):
    db = get_db()
    posts = db.execute('''
        SELECT p.*, u.username,
               (SELECT COUNT(*) FROM comments WHERE post_id=p.id) as comment_count,
               (SELECT COUNT(*) FROM likes WHERE post_id=p.id) as like_count
        FROM posts p JOIN users u ON p.author_id=u.id
        WHERE p.category=? ORDER BY p.created_at DESC
    ''', (cat,)).fetchall()
    return render_template('index.html', posts=posts, active_category=cat)

if __name__ == '__main__':
    init_db()
    app.run(debug=True)