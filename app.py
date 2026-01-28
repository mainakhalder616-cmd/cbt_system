import os
import sqlite3
import pandas as pd
from flask import Flask, render_template, request, redirect, url_for, jsonify, g, session

app = Flask(__name__, template_folder='.')
app.config['UPLOAD_FOLDER'] = 'uploads'
app.secret_key = 'secure123'  # <--- REQUIRED for login sessions
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

DATABASE = 'exam_system.db'

# ... (Keep get_db, close_connection, and init_db functions exactly the same as before) ...
def get_db():
    db = getattr(g, '_database', None)
    if db is None:
        db = g._database = sqlite3.connect(DATABASE)
        db.row_factory = sqlite3.Row
    return db

@app.teardown_appcontext
def close_connection(exception):
    db = getattr(g, '_database', None)
    if db is not None:
        db.close()

def init_db():
    with app.app_context():
        db = get_db()
        db.execute('''
            CREATE TABLE IF NOT EXISTS questions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                question_text TEXT NOT NULL,
                option_a TEXT NOT NULL,
                option_b TEXT NOT NULL,
                option_c TEXT NOT NULL,
                option_d TEXT NOT NULL,
                correct_answer TEXT NOT NULL
            )
        ''')
        db.commit()

# --- Routes ---

@app.route('/')
def home():
    return render_template('index.html')

# NEW: Login Route
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        password = request.form['password']
        if password == 'admin123':  # <--- SET YOUR PASSWORD HERE
            session['admin_logged_in'] = True
            return redirect(url_for('admin'))
        else:
            return "Incorrect Password! <a href='/login'>Try Again</a>"
    return render_template('login.html')

# NEW: Logout Route
@app.route('/logout')
def logout():
    session.pop('admin_logged_in', None)
    return redirect(url_for('home'))

# UPDATED: Admin Interface (Protected)
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    # SECURITY CHECK
    if not session.get('admin_logged_in'):
        return redirect(url_for('login'))

    if request.method == 'POST':
        if 'file' not in request.files:
            return 'No file part'
        file = request.files['file']
        if file.filename == '':
            return 'No selected file'
        
        if file:
            filepath = os.path.join(app.config['UPLOAD_FOLDER'], file.filename)
            file.save(filepath)
            
            try:
                df = pd.read_excel(filepath)
                db = get_db()
                db.execute('DELETE FROM questions') 
                
                for _, row in df.iterrows():
                    db.execute('''
                        INSERT INTO questions (question_text, option_a, option_b, option_c, option_d, correct_answer)
                        VALUES (?, ?, ?, ?, ?, ?)
                    ''', (row['Question'], row['OptionA'], row['OptionB'], row['OptionC'], row['OptionD'], row['CorrectAnswer']))
                db.commit()
                return "Questions uploaded! <a href='/'>Go Home</a> | <a href='/logout'>Logout</a>"
            except Exception as e:
                return f"Error: {e}"

    return render_template('admin.html')

# ... (Keep /exam, /api/questions, and /api/submit routes exactly the same) ...
@app.route('/exam')
def exam():
    return render_template('exam.html')

@app.route('/api/questions')
def get_questions():
    db = get_db()
    cur = db.execute('SELECT * FROM questions')
    questions = [dict(row) for row in cur.fetchall()]
    return jsonify(questions)

@app.route('/api/submit', methods=['POST'])
def submit_exam():
    data = request.json
    answers = data.get('answers', {})
    db = get_db()
    cur = db.execute('SELECT id, correct_answer FROM questions')
    correct_map = {str(row['id']): row['correct_answer'] for row in cur.fetchall()}
    score = 0
    total = len(correct_map)
    for q_id, user_ans in answers.items():
        if correct_map.get(q_id) == user_ans:
            score += 1
    return jsonify({'score': score, 'total': total})

if __name__ == '__main__':
    init_db()
    app.run(debug=True)