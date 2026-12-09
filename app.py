from flask import Flask, render_template, request, redirect, url_for, flash, session
import sqlite3
from pathlib import Path
import re
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET_KEY', 'development-secret-change-before-deployment')
DB_PATH = Path('/tmp/robofiesta.db') if os.environ.get('VERCEL') else Path(__file__).with_name('robofiesta.db')
ADMIN_PHONE = re.sub(r'\D', '', os.environ.get('ROBOFIESTA_ADMIN_PHONE', '8884897774'))
ADMIN_PASSWORD = os.environ.get('ROBOFIESTA_ADMIN_PASSWORD') or '6MINPROJ'

DEFAULT_EVENTS = [
    {"id":"bot_battle","name":"Bot Battle Arena","tag":"Combat robotics","day":"Day 1","time":"10:00 AM – 1:00 PM","place":"Main Arena","team":"2–4 members","prize":"₹15,000 (placeholder)","desc":"Put your custom robot through a test of strategy, control and engineering in the arena.","rules":["Teams must bring a working robot and controller.","Safety inspection is required before the round.","Only registered team members may operate the robot."],"contact":"events@robofiesta.example"},
    {"id":"line_follower","name":"Line Follower Sprint","tag":"Autonomous robotics","day":"Day 1","time":"2:00 PM – 4:00 PM","place":"Track Zone","team":"1–3 members","prize":"₹8,000 (placeholder)","desc":"Build an autonomous bot that follows the track accurately and finishes in the fastest time.","rules":["The robot must run autonomously after start.","Track dimensions and scoring details: to be announced.","One practice run per team (placeholder)."],"contact":"events@robofiesta.example"},
    {"id":"innovation_pitch","name":"Robo Innovation Pitch","tag":"Ideas & prototypes","day":"Day 2","time":"10:30 AM – 12:30 PM","place":"Innovation Hall","team":"1–3 members","prize":"₹10,000 (placeholder)","desc":"Pitch a robotics idea or prototype that can solve a real-world problem.","rules":["A short presentation is required.","Prototype/demo is encouraged but not mandatory.","Evaluation criteria will be shared by organizers."],"contact":"events@robofiesta.example"},
    {"id":"robo_quiz","name":"Circuit Quest Quiz","tag":"Tech quiz","day":"Day 2","time":"1:30 PM – 3:00 PM","place":"Seminar Room","team":"2 members","prize":"₹5,000 (placeholder)","desc":"A fast-paced quiz covering robotics, electronics, coding and engineering fundamentals.","rules":["Teams consist of two participants.","Bring a valid student ID.","Quiz format and tie-break rules: to be announced."],"contact":"events@robofiesta.example"},
]

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS events (
            id TEXT PRIMARY KEY,
            name TEXT NOT NULL,
            tag TEXT NOT NULL DEFAULT 'Robotics',
            day TEXT NOT NULL DEFAULT 'To be announced',
            time TEXT NOT NULL DEFAULT 'To be announced',
            place TEXT NOT NULL DEFAULT 'To be announced',
            team TEXT NOT NULL DEFAULT '1–4 members',
            prize TEXT NOT NULL DEFAULT 'To be announced',
            description TEXT NOT NULL DEFAULT '',
            rules TEXT NOT NULL DEFAULT '',
            contact TEXT NOT NULL DEFAULT 'events@robofiesta.example',
            capacity INTEGER NOT NULL DEFAULT 20,
            active INTEGER NOT NULL DEFAULT 1
        )""")
        conn.execute("""CREATE TABLE IF NOT EXISTS registrations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT NOT NULL,
            phone TEXT NOT NULL,
            college TEXT NOT NULL,
            event_id TEXT NOT NULL,
            team_name TEXT NOT NULL,
            team_size INTEGER NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )""")
        existing = conn.execute('SELECT COUNT(*) FROM events').fetchone()[0]
        if existing == 0:
            for event in DEFAULT_EVENTS:
                conn.execute(
                    """INSERT INTO events
                    (id,name,tag,day,time,place,team,prize,description,rules,contact,capacity)
                    VALUES (?,?,?,?,?,?,?,?,?,?,?,20)""",
                    (event['id'], event['name'], event['tag'], event['day'], event['time'],
                     event['place'], event['team'], event['prize'], event['desc'],
                     '\\n'.join(event['rules']), event['contact'])
                )

def get_events(active_only=True):
    with db() as conn:
        query = 'SELECT * FROM events'
        if active_only:
            query += ' WHERE active=1'
        query += ' ORDER BY name'
        rows = conn.execute(query).fetchall()
    result = []
    for row in rows:
        item = dict(row)
        item['desc'] = item.pop('description')
        item['rules'] = [line for line in item['rules'].splitlines() if line]
        result.append(item)
    return result

def user_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if session.get('role') != 'user':
            flash('Please enter through the User Login first.', 'error')
            return redirect(url_for('portal'))
        return fn(*args, **kwargs)
    return wrapped

def admin_required(fn):
    @wraps(fn)
    def wrapped(*args, **kwargs):
        if session.get('role') != 'admin':
            return redirect(url_for('admin_login'))
        return fn(*args, **kwargs)
    return wrapped

@app.route('/')
def portal():
    if session.get('role') == 'user':
        return redirect(url_for('home'))
    if session.get('role') == 'admin':
        return redirect(url_for('organizer'))
    return render_template('portal.html')

@app.route('/user-login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        name = request.form.get('full_name', '').strip()
        phone = request.form.get('phone', '').strip()
        if len(name) < 2 or not re.fullmatch(r'[0-9+()\s-]{7,20}', phone):
            flash('Enter your name and a valid mobile number.', 'error')
            return render_template('portal.html', show_user=True)
        session.clear()
        session.update(role='user', user_name=name, user_phone=phone)
        flash(f'Welcome, {name}! Choose your game and register.', 'success')
        return redirect(url_for('home'))
    return render_template('portal.html', show_user=True)

@app.route('/admin-login', methods=['GET', 'POST'])
def admin_login():
    if request.method == 'POST':
        phone = re.sub(r'\D', '', request.form.get('phone', ''))
        password = request.form.get('password', '').strip()
        if phone == ADMIN_PHONE and password == ADMIN_PASSWORD:
            session.clear()
            session['role'] = 'admin'
            return redirect(url_for('organizer'))
        flash('Incorrect admin mobile number or password.', 'error')
    return render_template('portal.html', show_admin=True)

@app.route('/home')
@user_required
def home():
    return render_template('index.html', events=get_events(), user_name=session.get('user_name'), user_phone=session.get('user_phone'))

@app.route('/register', methods=['POST'])
@user_required
def register():
    name = session.get('user_name', '').strip()
    phone = session.get('user_phone', '').strip()
    email = request.form.get('email', '').strip()
    college = request.form.get('college', '').strip()
    event_id = request.form.get('event_id', '').strip()
    team_name = request.form.get('team_name', '').strip()
    try:
        team_size = int(request.form.get('team_size', '0'))
    except ValueError:
        team_size = 0
    with db() as conn:
        valid_event = conn.execute('SELECT * FROM events WHERE id=? AND active=1', (event_id,)).fetchone()
        registered = conn.execute('SELECT COUNT(*) FROM registrations WHERE event_id=?', (event_id,)).fetchone()[0]
        if not valid_event:
            flash('Please choose an available game.', 'error')
            return redirect(url_for('home') + '#register')
        if registered >= valid_event['capacity']:
            flash('Sorry, this game has reached its 20-team registration limit.', 'error')
            return redirect(url_for('home') + '#register')
        if not all([name, phone, email, college, team_name]) or not re.fullmatch(r'[^@\s]+@[^@\s]+\.[^@\s]+', email) or not re.fullmatch(r'[0-9+\-\s()]{7,20}', phone) or not 1 <= team_size <= 8:
            flash('Please check every field and enter valid details.', 'error')
            return redirect(url_for('home') + '#register')
        conn.execute('INSERT INTO registrations (full_name,email,phone,college,event_id,team_name,team_size) VALUES (?,?,?,?,?,?,?)',
                     (name, email, phone, college, event_id, team_name, team_size))
    flash('Registration received! Your entry has been saved for the selected game.', 'success')
    return redirect(url_for('home') + '#register')

@app.route('/organizer')
@admin_required
def organizer():
    with db() as conn:
        registrations = conn.execute('SELECT * FROM registrations ORDER BY created_at DESC').fetchall()
        event_rows = conn.execute("""SELECT e.*, COUNT(r.id) AS registered
            FROM events e LEFT JOIN registrations r ON r.event_id=e.id
            GROUP BY e.id ORDER BY e.name""").fetchall()
    event_list = [dict(row) for row in event_rows]
    count_map = {row['id']: row['registered'] for row in event_rows}
    events = {row['id']: row['name'] for row in event_rows}
    return render_template('organizer.html', registrations=registrations,
                           events=events, event_list=event_list,
                           count_map=count_map, total=len(registrations))

@app.route('/admin/games/add', methods=['POST'])
@admin_required
def add_game():
    name = request.form.get('name', '').strip()
    if len(name) < 3:
        flash('Enter a game name with at least 3 characters.', 'error')
        return redirect(url_for('organizer') + '#manage-games')
    game_id = re.sub(r'[^a-z0-9]+', '_', name.lower()).strip('_')
    with db() as conn:
        if conn.execute('SELECT 1 FROM events WHERE id=?', (game_id,)).fetchone():
            game_id += '_' + str(int(__import__('time').time()))
        conn.execute("""INSERT INTO events
            (id,name,tag,day,time,place,team,prize,description,rules,contact,capacity)
            VALUES (?,?,?,?,?,?,?,?,?,?,?,20)""",
            (game_id, name, request.form.get('tag','New game').strip(),
             request.form.get('day','To be announced').strip(),
             request.form.get('time','To be announced').strip(),
             request.form.get('place','To be announced').strip(),
             request.form.get('team','1–4 members').strip(),
             request.form.get('prize','To be announced').strip(),
             request.form.get('description','').strip(),
             request.form.get('rules','').strip(),
             request.form.get('contact','events@robofiesta.example').strip()))
    flash('New game added. It is now available for student registration.', 'success')
    return redirect(url_for('organizer') + '#manage-games')

@app.route('/admin/games/<game_id>/update', methods=['POST'])
@admin_required
def update_game(game_id):
    name = request.form.get('name', '').strip()
    if len(name) < 3:
        flash('Game name must contain at least 3 characters.', 'error')
        return redirect(url_for('organizer') + '#manage-games')
    with db() as conn:
        conn.execute("""UPDATE events SET name=?, tag=?, day=?, time=?, place=?, team=?,
            prize=?, description=?, rules=?, contact=? WHERE id=?""",
            (name, request.form.get('tag','').strip(), request.form.get('day','').strip(),
             request.form.get('time','').strip(), request.form.get('place','').strip(),
             request.form.get('team','').strip(), request.form.get('prize','').strip(),
             request.form.get('description','').strip(), request.form.get('rules','').strip(),
             request.form.get('contact','').strip(), game_id))
    flash('Game details updated.', 'success')
    return redirect(url_for('organizer') + '#manage-games')

@app.route('/admin/games/<game_id>/delete', methods=['POST'])
@admin_required
def delete_game(game_id):
    with db() as conn:
        # Preserve registration history; mark game inactive instead of deleting records.
        conn.execute('UPDATE events SET active=0 WHERE id=?', (game_id,))
    flash('Game removed from the student registration page. Existing registrations are preserved.', 'success')
    return redirect(url_for('organizer') + '#manage-games')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out.', 'success')
    return redirect(url_for('portal'))

@app.route('/health')
def health():
    return {'status': 'ok'}

init_db()

if __name__ == '__main__':
    app.run(debug=True)
