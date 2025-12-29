from flask import Flask, render_template, flash, request,redirect, url_for, session
import mysql.connector
import os
import datetime
from PIL import Image 
from werkzeug.utils import secure_filename


app = Flask(__name__)
app.secret_key = 'secret123'
def get_db_connection():
    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="tourism_site"
    )
    return conn

@app.route('/')
def index():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM packages")
    packages = cursor.fetchall()

    return render_template('index.html', packages=packages)

@app.route('/admin_login', methods=['GET', 'POST']) 
def admin_login():
   
    if request.method == 'POST': 
        conn = get_db_connection()
        cursor  = conn.cursor(dictionary=True)

        username = request.form['username']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s", (username, password))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['role'] = user['role']
            
            cursor.close()
            conn.close()
            return redirect(url_for('admin_dashboard'))
    
        else:
            flash("❌ Invalid Admin Username or Password")
            return redirect(url_for('admin_login'))
    
    return render_template('admin_login.html')

@app.route('/admin_dashboard', methods=['GET' ,'POST'] )
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id, username FROM users WHERE role = 'user' ORDER BY username")
    users = cursor.fetchall()

    cursor.execute("SELECT * FROM packages ORDER BY updated_at DESC")
    packages = cursor.fetchall()

    admin_info = {
        'username': session.get('username'),
        'id': session.get('user_id')
    }

    cursor.close()
    conn.close()

    return render_template('Admin_Dashboard.html', users=users, admin=admin_info, packages=packages)


@app.route('/admin/update/<int:package_id>', methods=['GET', 'POST'])
def admin_update_package(package_id):

    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM packages WHERE package_id=%s", (package_id,))
    package = cursor.fetchall()

    if request.method == 'POST':
        cursor.execute("""
            UPDATE packages SET
            title=%s,
            destination=%s,
            country=%s,
            description=%s,
            package_tier=%s,
            price=%s,
            duration_days=%s,
            best_time=%s,
            weather=%s,
            inclusions=%s,
            exclusions=%s,
            image=%s,
            is_featured=%s,
            is_active=%s,
            updated_at=NOW()
            WHERE package_id=%s
        """, (
            request.form['title'],
            request.form['destination'],
            request.form['country'],
            request.form.get('description'),
            request.form['package_tier'],
            request.form['price'],
            request.form.get('duration_days', 7),
            request.form.get('best_time'),
            request.form.get('weather'),
            request.form.get('inclusions'),
            request.form.get('exclusions'),
            request.form.get('image'),
            1 if request.form.get('is_featured') else 0,
            1 if request.form.get('is_active') else 0,
            package_id
        ))

        conn.commit()
        return redirect(url_for('admin_dashboard', package_id=package_id))

    cursor.execute("SELECT * FROM packages WHERE package_id=%s", (package_id,))
    package = cursor.fetchone()

    return render_template('Edit_Package.html', package_id=package_id, package=package)

@app.route('/admin/delete_package/<int:package_id>')
def admin_delete_package(package_id):
    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor()
    
    cursor.execute("DELETE FROM packages WHERE package_id = %s", (package_id,))
    
    conn.commit()
    cursor.close()
    conn.close()
    
    flash("✅ Recipe deleted successfully!")
    return redirect(url_for('View_Packages.html'))

@app.route('/admin/add_package', methods=['GET', 'POST'])
def admin_add_package():

    if 'user_id' not in session or session['role'] != 'admin':
        flash("Please login as admin first.")
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if request.method == 'POST':
        title = request.form['title']
        destination = request.form['destination']
        country = request.form['country']
        description = request.form.get('description')
        package_tier = request.form['package_tier']
        price = request.form['price']
        duration_days = request.form.get('duration_days', 7)
        best_time = request.form.get('best_time')
        weather = request.form.get('weather')
        inclusions = request.form.get('inclusions')
        exclusions = request.form.get('exclusions')
        is_featured = 1 if request.form.get('is_featured') else 0
        is_active = 1 if request.form.get('is_active') else 0
        updated_at = datetime.datetime.now()

        # ===== IMAGE UPLOAD =====
        picture_path = None

        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                unique_name = f"package_{session['username']}_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"

                upload_dir = 'static/uploads/packages'
                os.makedirs(upload_dir, exist_ok=True)

                filepath = os.path.join(upload_dir, unique_name)
                file.save(filepath)

                # Resize image
                try:
                    img = Image.open(filepath)
                    img.thumbnail((600, 600))
                    img.save(filepath)
                except:
                    pass

                picture_path = f"uploads/packages/{unique_name}"

        try:
            cursor.execute("""
                INSERT INTO packages (
                    title, destination, country, description, package_tier, price,
                    duration_days, best_time, weather, inclusions, exclusions, image,
                    is_featured, is_active, updated_at
                ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
            """, (
                title, destination, country, description, package_tier, price,
                duration_days, best_time, weather, inclusions, exclusions,
                picture_path, is_featured, is_active, updated_at
            ))

            conn.commit()
            flash("✅ Package added successfully!", "success")

        except Exception as e:
            conn.rollback()
            flash(f"❌ Error adding package: {str(e)}", "danger")

        finally:
            cursor.close()
            conn.close()

        return redirect(url_for('admin_add_package'))

    return render_template('Add_Package.html')

        

if __name__ == '__main__':
    app.run(debug=True)