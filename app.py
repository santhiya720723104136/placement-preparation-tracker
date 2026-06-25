from flask import Flask, render_template, request, jsonify, redirect, url_for
from database import init_db, get_db
from datetime import datetime, timedelta, date

app = Flask(__name__)
app.config['SECRET_KEY'] = 'placement-tracker-secret-2024'
app.config['DATABASE'] = 'instance/placement.db'

with app.app_context():
    init_db(app)

@app.context_processor
def inject_now():
    return {'now': date.today().strftime('%d %b %Y')}

# ─── Dashboard ───────────────────────────────────────────────────────────────

@app.route('/')
def dashboard():
    db = get_db(app)
    total  = db.execute("SELECT COUNT(*) FROM problems").fetchone()[0]
    easy   = db.execute("SELECT COUNT(*) FROM problems WHERE difficulty='Easy'").fetchone()[0]
    medium = db.execute("SELECT COUNT(*) FROM problems WHERE difficulty='Medium'").fetchone()[0]
    hard   = db.execute("SELECT COUNT(*) FROM problems WHERE difficulty='Hard'").fetchone()[0]
    today  = date.today().isoformat()
    today_hours = db.execute(
        "SELECT COALESCE(SUM(dsa+aptitude+python+core_subjects),0) FROM study_hours WHERE study_date=?", (today,)
    ).fetchone()[0]
    streak = calculate_streak(db)
    goals  = db.execute("SELECT * FROM goals").fetchall()
    recent = db.execute("SELECT * FROM problems ORDER BY date_solved DESC LIMIT 5").fetchall()
    db.close()
    return render_template('dashboard.html',
        total=total, easy=easy, medium=medium, hard=hard,
        today_hours=today_hours, streak=streak, goals=goals, recent=recent)

# ─── DSA Problems ────────────────────────────────────────────────────────────

@app.route('/problems')
def problems():
    db     = get_db(app)
    topic  = request.args.get('topic', '')
    diff   = request.args.get('difficulty', '')
    search = request.args.get('search', '')
    query  = "SELECT * FROM problems WHERE 1=1"
    params = []
    if topic:
        query += " AND topic=?"; params.append(topic)
    if diff:
        query += " AND difficulty=?"; params.append(diff)
    if search:
        query += " AND problem_name LIKE ?"; params.append(f'%{search}%')
    query += " ORDER BY date_solved DESC"
    probs  = db.execute(query, params).fetchall()
    topics = db.execute("SELECT DISTINCT topic FROM problems ORDER BY topic").fetchall()
    db.close()
    return render_template('problems.html', problems=probs, topics=topics,
                           selected_topic=topic, selected_diff=diff, search=search)

@app.route('/problems/add', methods=['GET','POST'])
def add_problem():
    if request.method == 'POST':
        db = get_db(app)
        db.execute("INSERT INTO problems (problem_name,platform,difficulty,topic,date_solved) VALUES(?,?,?,?,?)",
            (request.form['problem_name'], request.form['platform'],
             request.form['difficulty'], request.form['topic'], request.form['date_solved']))
        db.commit(); db.close()
        return redirect(url_for('problems'))
    return render_template('add_problem.html')

@app.route('/problems/edit/<int:pid>', methods=['GET','POST'])
def edit_problem(pid):
    db = get_db(app)
    if request.method == 'POST':
        db.execute("UPDATE problems SET problem_name=?,platform=?,difficulty=?,topic=?,date_solved=? WHERE id=?",
            (request.form['problem_name'], request.form['platform'],
             request.form['difficulty'], request.form['topic'],
             request.form['date_solved'], pid))
        db.commit(); db.close()
        return redirect(url_for('problems'))
    prob = db.execute("SELECT * FROM problems WHERE id=?", (pid,)).fetchone()
    db.close()
    return render_template('edit_problem.html', problem=prob)

@app.route('/problems/delete/<int:pid>', methods=['POST'])
def delete_problem(pid):
    db = get_db(app)
    db.execute("DELETE FROM problems WHERE id=?", (pid,))
    db.commit(); db.close()
    return redirect(url_for('problems'))

# ─── Study Hours ─────────────────────────────────────────────────────────────

@app.route('/study-hours', methods=['GET','POST'])
def study_hours():
    db = get_db(app)
    if request.method == 'POST':
        d    = request.form['study_date']
        vals = (float(request.form.get('dsa',0)),
                float(request.form.get('aptitude',0)),
                float(request.form.get('python',0)),
                float(request.form.get('core_subjects',0)))
        if db.execute("SELECT id FROM study_hours WHERE study_date=?", (d,)).fetchone():
            db.execute("UPDATE study_hours SET dsa=?,aptitude=?,python=?,core_subjects=? WHERE study_date=?",
                       (*vals, d))
        else:
            db.execute("INSERT INTO study_hours (study_date,dsa,aptitude,python,core_subjects) VALUES(?,?,?,?,?)",
                       (d, *vals))
        db.commit(); db.close()
        return redirect(url_for('study_hours'))
    today      = date.today()
    week_start = today - timedelta(days=6)
    records    = db.execute("SELECT * FROM study_hours ORDER BY study_date DESC LIMIT 30").fetchall()
    weekly     = db.execute("""SELECT study_date,dsa,aptitude,python,core_subjects,
                                      dsa+aptitude+python+core_subjects as total
                               FROM study_hours WHERE study_date>=? ORDER BY study_date""",
                            (week_start.isoformat(),)).fetchall()
    monthly_sum = db.execute("""SELECT COALESCE(SUM(dsa),0),COALESCE(SUM(aptitude),0),
                                       COALESCE(SUM(python),0),COALESCE(SUM(core_subjects),0)
                                FROM study_hours WHERE study_date>=?""",
                             ((today-timedelta(days=29)).isoformat(),)).fetchone()
    today_rec  = db.execute("SELECT * FROM study_hours WHERE study_date=?", (today.isoformat(),)).fetchone()
    db.close()
    return render_template('study_hours.html', records=records, weekly=weekly,
        monthly_sum=monthly_sum, today=today.isoformat(), today_rec=today_rec)

# ─── Analytics ───────────────────────────────────────────────────────────────

@app.route('/analytics')
def analytics():
    return render_template('analytics.html')

@app.route('/api/analytics')
def api_analytics():
    db = get_db(app)
    weeks = []
    for i in range(7, -1, -1):
        end   = date.today() - timedelta(weeks=i)
        start = end - timedelta(days=6)
        cnt   = db.execute("SELECT COUNT(*) FROM problems WHERE date_solved BETWEEN ? AND ?",
                           (start.isoformat(), end.isoformat())).fetchone()[0]
        weeks.append({'label': f'W-{i}' if i > 0 else 'This Week', 'count': cnt})
    topics    = [{'topic': r['topic'], 'count': r['cnt']} for r in
                 db.execute("SELECT topic, COUNT(*) cnt FROM problems GROUP BY topic ORDER BY cnt DESC").fetchall()]
    diffs     = {r['difficulty']: r['cnt'] for r in
                 db.execute("SELECT difficulty, COUNT(*) cnt FROM problems GROUP BY difficulty").fetchall()}
    hours     = [dict(r) for r in
                 db.execute("SELECT study_date,dsa,aptitude,python,core_subjects FROM study_hours WHERE study_date>=? ORDER BY study_date",
                            ((date.today()-timedelta(days=13)).isoformat(),)).fetchall()]
    platforms = {r['platform']: r['cnt'] for r in
                 db.execute("SELECT platform, COUNT(*) cnt FROM problems GROUP BY platform").fetchall()}
    db.close()
    return jsonify(weeks=weeks, topics=topics, diffs=diffs, hours=hours, platforms=platforms)

# ─── Goals ───────────────────────────────────────────────────────────────────

@app.route('/goals', methods=['GET','POST'])
def goals():
    db = get_db(app)
    if request.method == 'POST':
        action = request.form.get('action')
        if action == 'add':
            db.execute("INSERT INTO goals (title,target,current,category) VALUES(?,?,?,?)",
                (request.form['title'], int(request.form['target']),
                 int(request.form.get('current',0)), request.form['category']))
        elif action == 'update':
            db.execute("UPDATE goals SET current=? WHERE id=?",
                (int(request.form['current']), int(request.form['goal_id'])))
        elif action == 'delete':
            db.execute("DELETE FROM goals WHERE id=?", (int(request.form['goal_id']),))
        db.commit(); db.close()
        return redirect(url_for('goals'))
    all_goals = db.execute("SELECT * FROM goals ORDER BY category,title").fetchall()
    db.close()
    return render_template('goals.html', goals=all_goals)

# ─── Streak ──────────────────────────────────────────────────────────────────

def calculate_streak(db):
    rows = db.execute("""SELECT DISTINCT date_solved FROM problems
                         UNION SELECT DISTINCT study_date FROM study_hours
                         ORDER BY date_solved DESC""").fetchall()
    if not rows:
        return {'current': 0, 'longest': 0}
    date_set = set()
    for r in rows:
        try: date_set.add(datetime.strptime(r[0], '%Y-%m-%d').date())
        except: pass
    today = date.today()
    cur = 0; d = today
    while d in date_set:
        cur += 1; d -= timedelta(days=1)
    sorted_dates = sorted(date_set)
    longest = streak = 0
    for i, dd in enumerate(sorted_dates):
        if i == 0 or (dd - sorted_dates[i-1]).days == 1: streak += 1
        else: streak = 1
        longest = max(longest, streak)
    return {'current': cur, 'longest': longest}

@app.route('/api/streak')
def api_streak():
    db = get_db(app)
    s = calculate_streak(db)
    db.close()
    return jsonify(s)

if __name__ == '__main__':
    app.run(debug=True, port=5000)
