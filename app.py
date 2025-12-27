from flask import Flask, render_template, flash, request,redirect, url_for, session
import mysql.connector
import os


app = Flask(__name__)
app.secret_key = 'secret123'
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="python assignment"
    )
    return conn

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin_login', methods=['GET', 'POST']) 
def admin_login():
   
    if request.method == 'POST': 
        conn = get_db_connection()
        cursor  = conn.cursor(dictionary=True)

        username = request.form['username']
        password = request.form['password']

        cursor.execute("SELECT * WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']

            # cursor.execute("SELECT COUNT(*) as count FROM")
            pending_count = cursor.fetchone()['count']

            cursor.close()
            conn.close()
            return redirect(url_for('admin_dashboard'))
    
        else:
            flash("❌ Invalid Admin Username or Password")
            return redirect(url_for('admin_login'))
    
    return render_template('admin_login.html')

@app.route('/admin_dashboard', methods=['GET' 'POST'] )
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id, username, email, phone, cnic, role, picture FROM users WHERE role = 'user' ORDER BY username")
    users = cursor.fetchall()

    cursor.execute("""
        SELECT f.id, f.message, f.email, f.created_at, u.username
        FROM feedbacks f
        JOIN users u ON f.user_id = u.id
        ORDER BY f.created_at DESC
    """)
    feedbacks = cursor.fetchall()
    
    cursor.close()
    conn.close()

    return render_template('AdminHome.html', users=users, pending_recipes=pending_recipes, approved_recipes=approved_recipes,rejected_recipes=rejected_recipes,
                           feedbacks=feedbacks)


if __name__ == '__main__':
    app.run(debug=True)