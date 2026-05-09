from flask import Flask, render_template, request, redirect, url_for, session, flash
import mysql.connector

app = Flask(__name__)
app.secret_key = 'ranjita_final_project'

def get_db():
    return mysql.connector.connect(host="localhost", user="root", password="", database="elearning_db")

@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email, pwd = request.form['email'], request.form['password']
        db = get_db(); cursor = db.cursor(dictionary=True)
        cursor.execute("SELECT * FROM students WHERE email=%s AND password=%s", (email, pwd))
        user = cursor.fetchone()
        if user:
            session['user_id'], session['user_name'] = user['student_id'], user['name']
            return redirect(url_for('dashboard'))
        flash("Invalid Credentials!", "danger")
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name, email, pwd = request.form['name'], request.form['email'], request.form['password']
        db = get_db(); cursor = db.cursor()
        try:
            cursor.execute("INSERT INTO students (name, email, password) VALUES (%s, %s, %s)", (name, email, pwd))
            db.commit(); return redirect(url_for('login'))
        except: flash("Email already exists!", "warning")
    return render_template('register.html')
@app.route('/dashboard')
def dashboard():
    if 'user_id' not in session: return redirect(url_for('login'))
    
    # Get the search query from the URL
    search_query = request.args.get('search', '')
    
    db = get_db()
    cursor = db.cursor(dictionary=True)
    
    # If there is a search query, filter the courses
    if search_query:
        query = "SELECT * FROM courses WHERE title LIKE %s OR category LIKE %s"
        cursor.execute(query, (f"%{search_query}%", f"%{search_query}%"))
    else:
        cursor.execute("SELECT * FROM courses")
        
    all_courses = cursor.fetchall()
    
    # Still show enrolled courses in sidebar
    cursor.execute("SELECT c.* FROM enrollments e JOIN courses c ON e.course_id = c.course_id WHERE e.student_id = %s", (session['user_id'],))
    my_courses = cursor.fetchall()
    
    return render_template('dashboard.html', courses=all_courses, my_courses=my_courses)


@app.route('/enroll/<int:course_id>')
def enroll(course_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    db = get_db(); cursor = db.cursor()
    cursor.execute("INSERT IGNORE INTO enrollments (student_id, course_id) VALUES (%s, %s)", (session['user_id'], course_id))
    db.commit(); return redirect(url_for('dashboard'))

@app.route('/learn/<int:course_id>')
def learn(course_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM courses WHERE course_id = %s", (course_id,))
    course = cursor.fetchone()
    if not course: return "Course not found", 404
    cursor.execute("SELECT * FROM enrollments WHERE student_id = %s AND course_id = %s", (session['user_id'], course_id))
    enrollment = cursor.fetchone()
    return render_template('learn.html', course=course, enrollment=enrollment)

@app.route('/complete/<int:course_id>', methods=['POST'])
def complete(course_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    db = get_db(); cursor = db.cursor(dictionary=True)
    
    # Check current progress
    cursor.execute("SELECT progress FROM enrollments WHERE student_id=%s AND course_id=%s", (session['user_id'], course_id))
    enrollment = cursor.fetchone()
    
    if enrollment and enrollment['progress'] < 80:
        flash("You must complete at least 80% of the course to earn a certificate!", "warning")
        return redirect(url_for('learn', course_id=course_id))

    cursor.execute(
        "UPDATE enrollments SET status='completed', completed_at=NOW() WHERE student_id=%s AND course_id=%s",
        (session['user_id'], course_id)
    )
    db.commit()
    return redirect(url_for('certificate', course_id=course_id))

@app.route('/certificate/<int:course_id>')
def certificate(course_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE student_id = %s", (session['user_id'],))
    student = cursor.fetchone()
    cursor.execute("SELECT * FROM courses WHERE course_id = %s", (course_id,))
    course = cursor.fetchone()
    cursor.execute("SELECT * FROM enrollments WHERE student_id=%s AND course_id=%s", (session['user_id'], course_id))
    enrollment = cursor.fetchone()
    if not course or not enrollment or enrollment['status'] != 'completed':
        return redirect(url_for('learn', course_id=course_id))
    return render_template('certificate.html',
        student_name=student['name'],
        course_title=course['title'],
        completed_at=enrollment['completed_at']
    )

@app.route('/recommendations')
def recommendations():
    if 'user_id' not in session: return redirect(url_for('login'))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM courses ORDER BY RAND() LIMIT 3")
    recommended_courses = cursor.fetchall()
    return render_template('recommendations.html', courses=recommended_courses, name=session.get('user_name'), student_id=session.get('user_id'))

@app.route('/profile')
def profile():
    if 'user_id' not in session: return redirect(url_for('login'))
    db = get_db(); cursor = db.cursor(dictionary=True)
    cursor.execute("SELECT * FROM students WHERE student_id = %s", (session['user_id'],))
    user = cursor.fetchone()
    
    # Fetch enrolled courses with status and progress
    cursor.execute("""
        SELECT c.*, e.status, e.progress 
        FROM enrollments e 
        JOIN courses c ON e.course_id = c.course_id 
        WHERE e.student_id = %s
    """, (session['user_id'],))
    enrolled_courses = cursor.fetchall()
    
    return render_template('profile.html', user=user, courses=enrolled_courses)

@app.route('/update_progress/<int:course_id>', methods=['POST'])
def update_progress(course_id):
    if 'user_id' not in session: return redirect(url_for('login'))
    db = get_db(); cursor = db.cursor(dictionary=True)
    
    # Increase progress by 20% each time (max 100%)
    cursor.execute("UPDATE enrollments SET progress = LEAST(progress + 20, 100) WHERE student_id = %s AND course_id = %s", (session['user_id'], course_id))
    db.commit()
    
    return redirect(url_for('learn', course_id=course_id))

@app.route('/certificates')
def certificates():
    if 'user_id' not in session: return redirect(url_for('login'))
    db = get_db(); cursor = db.cursor(dictionary=True)
    # Fetch all completed courses for the current student
    cursor.execute("""
        SELECT c.*, e.completed_at 
        FROM enrollments e 
        JOIN courses c ON e.course_id = c.course_id 
        WHERE e.student_id = %s AND e.status = 'completed'
    """, (session['user_id'],))
    completed_courses = cursor.fetchall()
    return render_template('certificates.html', courses=completed_courses)

@app.route('/logout')
def logout():
    session.clear(); return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)