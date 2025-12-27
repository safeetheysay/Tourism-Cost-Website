from flask import Flask, render_template, flash, request,redirect, url_for, session
import mysql.connector
import os


app = Flask(__name__)
app.secret_key = 'secret123'

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/admin_login', methods=['GET', 'POST']) 
def admin_login():
    conn = get_db_connection()
    cursor  = conn.cursor(dictionary=True)

    username = request.form['username']
    password = request.form['password']

    cursor.execute("SELECT * WHERE username=%s AND password=%s")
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


if __name__ == '__main__':
    app.run(debug=True)