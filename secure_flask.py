import os
import secrets
import sqlite3
from contextlib import closing
from html import escape

from flask import Flask, abort, redirect, render_template, request, session
from werkzeug.security import check_password_hash

app = Flask(__name__, template_folder='999966/src/templates')
app.config.update(
    SECRET_KEY=os.environ.get('SECRET_KEY') or secrets.token_hex(32),
    SESSION_COOKIE_SECURE=True, SESSION_COOKIE_HTTPONLY=True, SESSION_COOKIE_SAMESITE='Lax',
)


def db():
    conn = sqlite3.connect(os.environ.get('DB_PATH', 'demo.sqlite3'))
    conn.row_factory = sqlite3.Row
    return conn


@app.after_request
def headers(response):
    for name, value in {
        'Content-Security-Policy': "default-src 'none'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'",
        'X-Frame-Options': 'DENY',
        'X-Content-Type-Options': 'nosniff',
        'Referrer-Policy': 'no-referrer',
        'Cache-Control': 'no-store',
    }.items():
        response.headers[name] = value
    return response


@app.get('/')
def index():
    return render_template('index.html')


@app.get('/echo')
def echo():
    return '<h1>Echo</h1><p>' + escape(request.args.get('msg', '')[:100]) + '</p>'


@app.get('/search')
def search():
    q = request.args.get('q', '')[:100]
    pattern = '%' + q + '%'
    with closing(db()) as conn:
        rows = conn.execute(
            'SELECT id, title, body FROM posts WHERE title LIKE ? OR body LIKE ?',
            (pattern, pattern),
        ).fetchall()
    return render_template('search.html', q=q, rows=rows, sql='[not displayed]')


@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        token = session.pop('csrf', '')
        if not token or not secrets.compare_digest(token, request.form.get('csrf', '')):
            abort(400)
        with closing(db()) as conn:
            row = conn.execute('SELECT id, password FROM users WHERE username = ?',
                               (request.form.get('username'),)).fetchone()
        if row and check_password_hash(row['password'], request.form.get('password', '')):
            session.clear()
            session['user_id'] = row['id']
            return redirect('/profile')
        app.logger.warning('Authentication denied')
    csrf = session['csrf'] = secrets.token_urlsafe()
    page = render_template('login.html', error=None)
    return page.replace('<form method="post">', f'<form method="post"><input type="hidden" name="csrf" value="{csrf}">')


@app.get('/profile')
def profile():
    if 'user_id' not in session:
        return redirect('/login')
    with closing(db()) as conn:
        user = conn.execute('SELECT id, username FROM users WHERE id = ?',
                            (session['user_id'],)).fetchone()
    if user is None:
        session.clear()
        return redirect('/login')
    return render_template('profile.html', user=user)
