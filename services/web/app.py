import os
from flask import Flask, request, redirect, url_for, render_template, session, flash
from sqlalchemy import create_engine, text
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = os.environ.get('SECRET_KEY', 'devsecret')
engine = create_engine(os.environ['DATABASE_URL'], pool_pre_ping=True)
PAGE = 20

@app.context_processor
def inject_user():
    return {'current_user': session.get('username')}

@app.route('/')
def home():
    page = max(1, int(request.args.get('page', 1)))
    with engine.connect() as conn:
        tweets = conn.execute(text('''
            SELECT u.username, t.created_at, t.text
            FROM tweets t
            JOIN users u ON u.id_users = t.id_users
            ORDER BY t.created_at DESC
            LIMIT :lim OFFSET :off
        '''), {'lim': PAGE, 'off': (page - 1) * PAGE}).fetchall()
    return render_template('home.html', tweets=tweets, page=page)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        with engine.connect() as conn:
            row = conn.execute(text('''
                SELECT c.password_hash
                FROM users u JOIN credentials c ON c.id_users = u.id_users
                WHERE u.username = :u
            '''), {'u': username}).fetchone()
        if row and check_password_hash(row[0], password):
            session['username'] = username
            return redirect(url_for('home'))
        flash('Invalid username or password.')
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('username', None)
    return redirect(url_for('home'))

@app.route('/create_account', methods=['GET', 'POST'])
def create_account():
    if request.method == 'POST':
        username = request.form.get('username', '').strip()
        p1 = request.form.get('password', '')
        p2 = request.form.get('password2', '')
        if not username or not p1:
            flash('Username and password are required.')
        elif p1 != p2:
            flash('Passwords do not match.')
        else:
            with engine.begin() as conn:
                exists = conn.execute(text('SELECT 1 FROM users WHERE username = :u'),
                                      {'u': username}).fetchone()
                if exists:
                    flash('That username already exists.')
                else:
                    uid = conn.execute(text(
                        'INSERT INTO users (username) VALUES (:u) RETURNING id_users'),
                        {'u': username}).scalar()
                    conn.execute(text(
                        'INSERT INTO credentials (id_users, password_hash) VALUES (:id, :h)'),
                        {'id': uid, 'h': generate_password_hash(p1)})
                    session['username'] = username
                    return redirect(url_for('home'))
    return render_template('create_account.html')

@app.route('/create_message', methods=['GET', 'POST'])
def create_message():
    if 'username' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        body = request.form.get('text', '').strip()
        if body:
            with engine.begin() as conn:
                conn.execute(text('''
                    INSERT INTO tweets (id_users, text)
                    SELECT id_users, :t FROM users WHERE username = :u
                '''), {'t': body, 'u': session['username']})
            return redirect(url_for('home'))
        flash('Message cannot be empty.')
    return render_template('create_message.html')

@app.route('/search')
def search():
    q = request.args.get('q', '').strip()
    page = max(1, int(request.args.get('page', 1)))
    results, suggestions = [], []
    if q:
        with engine.connect() as conn:
            results = conn.execute(text('''
                SELECT u.username, t.created_at,
                       ts_headline('english', t.text,
                                   websearch_to_tsquery('english', :q), 'StartSel=<mark>, StopSel=</mark>') AS snippet,
                       ts_rank(t.search_vector,
                               websearch_to_tsquery('english', :q)) AS rank
                FROM tweets t
                JOIN users u ON u.id_users = t.id_users
                WHERE t.search_vector @@ websearch_to_tsquery('english', :q)
                ORDER BY rank DESC
                LIMIT :lim OFFSET :off
            '''), {'q': q, 'lim': PAGE, 'off': (page - 1) * PAGE}).fetchall()
            suggestions = conn.execute(text('''
                SELECT word FROM words
                WHERE word % :q
                ORDER BY similarity(word, :q) DESC
                LIMIT 5
            '''), {'q': q}).fetchall()
    return render_template('search.html', q=q, results=results,
                           page=page, suggestions=suggestions)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
