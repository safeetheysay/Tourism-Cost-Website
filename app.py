from flask import Flask, render_template, flash, request,redirect, url_for, session
import mysql.connector
import os
from datetime import datetime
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

app.config['UPLOAD_FOLDER'] = 'static/uploads/packages'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024 # This means 16 MB
app.config['ALLOWED_EXTENSIONS'] = {'jpg', 'png', 'jpeg', 'gif'}
def allowed_file(filename):
    return '.' in filename and \
        filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

@app.route('/')
def index():

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM packages")
    packages = cursor.fetchall()

    return render_template('index.html', packages=packages, home=True)

@app.route('/user_profile', methods=['GET','POST'])
def profile():
    if 'user_id' not in session or session['role'] != 'user':
        flash("❌ Please Login as User First!")
        return redirect(url_for('user_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    username = session['username']
    email = session['email']

    cursor.execute("SELECT * FROM users WHERE username=%s OR email=%s", 
    (username, email))
    user = cursor.fetchone()

    cursor.execute("SELECT * FROM packages ORDER BY updated_at DESC ")
    packages = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template('Profile.html',user=user, packages=packages, find=True)


@app.route('/user_update_profile', methods=['GET','POST'])
def user_update_profile():
    if 'user_id' not in session or session['role'] != 'user':
        flash("❌ Please Login as User First!")
        return redirect(url_for('user_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    username = session['username']
    email = session['email']

    cursor.execute("SELECT * FROM users WHERE username=%s OR email=%s", 
    (username, email))
    user = cursor.fetchone()

    if request.method == 'POST':
        username = request.form['username']
        username = request.form['email']
        username = request.form['phone']
        username = request.form['cnic']
        password = request.form['password']
    cursor.close()
    conn.close()

    return render_template('Profile.html', user=user)

@app.route('/update_profile', methods=['GET', 'POST'])
def update_profile():
    if 'user_id' not in session or session['role'] != 'user':
        return redirect(url_for('user_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM users WHERE id = %s", (session['user_id'],))
    user = cursor.fetchone()

    if not user:
        flash("❌ User not found")
        return redirect(url_for('user_login'))
    
    if request.method == 'POST':
        
        if 'remove_picture' in request.form:
            if user['picture']:
                old_image_path = os.path.join('static', user['picture'])
                if os.path.exists(old_image_path):
                    os.remove(old_image_path)
            
            cursor.execute("UPDATE users SET picture='' WHERE id=%s", (session['user_id'],))
            session['picture'] = ''
            
            conn.commit()
            cursor.close()
            conn.close()
            flash("✅ Profile picture removed successfully!")
            return redirect(url_for('profile'))

        user_id = session['user_id']
        
        username = request.form.get('username', user['username'])
        email = request.form.get('email', user['email'])
        phone = request.form.get('phone', user.get('phone', ''))
        cnic = request.form.get('cnic', user.get('cnic', ''))
        current_password = request.form.get('current_password', '')
        new_password = request.form.get('new_password', '')
        confirm_password = request.form.get('confirm_password', '')

        picture_path = user['picture']

        if 'picture' in request.files:
            file = request.files['picture']
            if file and file.filename != '' and allowed_file(file.filename):
                if user['picture']:
                    old_image_path = os.path.join('static', user['picture'])
                    if os.path.exists(old_image_path):
                        os.remove(old_image_path)
                
                filename = secure_filename(file.filename)
                unique_filename = f"{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                filepath = os.path.join('static/uploads/users', unique_filename)
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                file.save(filepath)

                try:
                    img = Image.open(filepath)
                    img.thumbnail((500, 500))
                    img.save(filepath)
                except:
                    pass

                picture_path = f"uploads/users/{unique_filename}"
        
        if username != user['username'] or email != user['email']:
            cursor.execute("SELECT * FROM users WHERE (username = %s OR email = %s) AND id != %s", (username, email, session['user_id']))
            if cursor.fetchone():
                flash("❌ Username or Email already exists! Choose another username/email") 
                cursor.close()
                conn.close()
                return redirect(url_for('update_profile'))

        update_query = "UPDATE users SET username=%s, email=%s, phone=%s, cnic=%s, picture=%s WHERE id=%s"
        cursor.execute(update_query, (username, email, phone, cnic, picture_path, session['user_id']))

        if current_password and new_password and confirm_password:
            if current_password != user['password']:
                flash("❌ Current password is incorrect")
                cursor.close()
                conn.close()
                return redirect(url_for('update_profile'))
            
            if new_password != confirm_password:
                flash("❌ New password and confirm password do not match")
                cursor.close()
                conn.close()
                return redirect(url_for('update_profile'))
            
            cursor.execute("UPDATE users SET password=%s, password_last_changed=%s WHERE id=%s", (new_password, datetime.now(), session['user_id']))
            flash("✅ Password updated successfully!")  

            
        else:
            flash("✅ Profile updated successfully!")

        # Update session
        session['email'] = email
        session['username'] = username
        session['picture'] = picture_path
        session['phone'] = phone
        session['cnic'] = cnic
        if new_password:
            session['password'] = new_password

        conn.commit()
        cursor.close()
        conn.close()
        
        return redirect(url_for('profile'))
    
    return render_template('Profile.html', user=user)

@app.route('/user_login', methods=['GET', 'POST'])
def user_login():
    if request.method == 'POST':
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        username = request.form['username']
        password = request.form['password']

        cursor.execute("SELECT * FROM users WHERE username=%s AND password=%s AND role='user'", (username, password))
        user = cursor.fetchone()

        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['email'] = user['email']
            session['role'] = user['role']
            
            cursor.close()
            conn.close()
            return redirect(url_for('profile'))
        else:
            flash("❌ Invalid Username or Password")
            return redirect(url_for('user_login'))
    
    return render_template('user_login.html', user=True)


@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        phone = request.form['phone']
        cnic = request.form['cnic']

        picture_path = None
        if 'picture' in request.files:
            file = request.files['picture']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                unique_filename = f"{username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                filepath = os.path.join('static/uploads/users', unique_filename)
                os.makedirs(os.path.dirname(filepath), exist_ok=True)
                file.save(filepath)

                # resize to avoid oversized images
                try:
                    img = Image.open(filepath)
                    img.thumbnail((500, 500))
                    img.save(filepath)
                except:
                    pass

                picture_path = f"uploads/users/{unique_filename}"
  
        conn = get_db_connection()
        cursor = conn.cursor(buffered=True)

        cursor.execute("SELECT * FROM users WHERE username = %s OR email=%s", (username,email,))
        if cursor.fetchone():
            flash("❌ Username already exists")
            cursor.close()
            conn.close()
            return redirect(url_for('register'))

        cursor.execute("""
            INSERT INTO users (username, email, password, picture, phone, cnic, role)
            VALUES (%s, %s, %s, %s, %s, %s, 'user')
        """, (username, email, password, picture_path, phone, cnic))
        conn.commit()
        cursor.close()
        conn.close()

        flash("✅ Registration successful! Please login.")
        return redirect(url_for('user_login'))

    return render_template('RegUser.html', register=True)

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
    
    return render_template('admin_login.html', admin=True)

@app.route('/admin_dashboard', methods=['GET' ,'POST'] )
def admin_dashboard():
    if 'user_id' not in session or session['role'] != 'admin':
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT id, username FROM users WHERE role = 'user' ORDER BY username")
    users = cursor.fetchall()

    cursor.execute("SELECT * FROM packages WHERE is_active = '1' ORDER BY updated_at DESC")
    packages = cursor.fetchall()

    admin_info = {
        'username': session.get('username'),
        'id': session.get('user_id')
    }

    cursor.close()
    conn.close()

    return render_template('Admin_Dashboard.html', users=users, admin=admin_info, packages=packages)


@app.route('/admin/review_inactive_packages', methods=['GET', 'POST'])
def manage_inactive():
    if 'user_id' not in session or session['role'] != 'admin':
        flash("❌ Please Login as Admin First!")
        return redirect(url_for('admin_login'))
    
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    username = session.get('username')
    
    cursor.execute("SELECT * FROM users WHERE username=%s ", (username,))
    admin = cursor.fetchone()

    cursor.execute("SELECT * FROM packages WHERE is_active = 0 ORDER BY updated_at DESC")
    packages = cursor.fetchall()
    return render_template('Inactive_Packages.html', packages=packages, admin=admin)


@app.route('/admin/update/<int:package_id>', methods=['GET', 'POST'])
def admin_update_package(package_id):

    if 'user_id' not in session or session.get('role') != 'admin':
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM packages WHERE package_id=%s", (package_id,))
    package = cursor.fetchone()

    next_page = request.args.get('next', url_for('admin_dashboard'))

    if not package:
        cursor.close()
        conn.close()
        flash("❌ Package not found!")
        return redirect(url_for('admin_dashboard'))

    if request.method == 'POST':
        try:
            title = request.form['title']
            destination = request.form['destination']
            country = request.form['country']
            description = request.form.get('description')
            package_tier = request.form['package_tier']
            price = request.form['price']
            duration_days = request.form.get('duration_days', package['duration_days'])
            best_time = request.form.get('best_time')
            weather = request.form.get('weather')
            inclusions = request.form.get('inclusions')
            exclusions = request.form.get('exclusions')
            is_featured = int(request.form.get('is_featured', package['is_featured']))
            is_active = int(request.form.get('is_active', package['is_active']))

            picture_path = package['image']
            file = request.files.get('image')

            if file and file.filename != '':
                filename = secure_filename(file.filename)
                upload_dir = 'static/uploads/packages'
                os.makedirs(upload_dir, exist_ok=True)

                unique_name = f"package_{session['username']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"
                filepath = os.path.join(upload_dir, unique_name)
                file.save(filepath)

                try:
                    img = Image.open(filepath)
                    img.thumbnail((600, 600))
                    img.save(filepath)
                except:
                    pass

                if package['image']:
                    old_path = os.path.join('static', package['image'])
                    if os.path.exists(old_path):
                        os.remove(old_path)

                picture_path = f"uploads/packages/{unique_name}"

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
                title, destination, country, description, package_tier, price,
                duration_days, best_time, weather, inclusions, exclusions,
                picture_path, is_featured, is_active, package_id
            ))

            conn.commit()
            flash("✅ Package updated successfully!")
            return redirect(next_page)

        except Exception as e:
            conn.rollback()
            flash(f"❌ Error updating package: {str(e)}")

        finally:
            cursor.close()
            conn.close()

    cursor.close()
    conn.close()
    return render_template('Edit_Package.html', package=package)



@app.route('/delete_account', methods=['POST'])

def delete_account():
    user_id = session['user_id']
    role = session['role']

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    if role == 'admin':
        flash("⚠️ Admin accounts cannot be deleted")
        return redirect(url_for('admin_profile'))
    cursor.execute("SELECT picture FROM users WHERE id=%s", (user_id,))
    user = cursor.fetchone()
    if user and user['picture']:
        pic_path = os.path.join(app.root_path,'static', user['picture'])

        if os.path.exists(pic_path):
            os.remove(pic_path)

    cursor.execute("DELETE from users WHERE id=%s", (user_id,))

    conn.commit()
    conn.close()
    cursor.close()
            
    session.clear()
    flash("✅ Your account has been deleted Successfully")
    return redirect(url_for('user_login'))
 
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
    return redirect(url_for('admin_dashboard'))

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
        is_featured = int(request.form.get('is_featured', 0))
        is_active = int(request.form.get('is_active', 1))

        updated_at = datetime.now()

        # ===== IMAGE UPLOAD =====
        picture_path = None

        if 'image' in request.files:
            file = request.files['image']
            if file and file.filename != '':
                filename = secure_filename(file.filename)
                unique_name = f"package_{session['username']}_{datetime.now().strftime('%Y%m%d_%H%M%S')}_{filename}"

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

        return redirect(url_for('admin_add_package',))

    return render_template('Add_Package.html')


@app.route('/view_details/<int:package_id>', methods=['GET', 'POST'])
def view_details(package_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    cursor.execute("SELECT * FROM packages WHERE package_id=%s", (package_id,))
    package = cursor.fetchone()

    cursor.close()
    conn.close()

    return render_template('View_Packages.html', package=package, package_id=package_id, home=True)

@app.route('/find_packages', methods=['GET', 'POST'])
def find_packages():

    if 'user_id' not in session or session['role'] != 'user':
        flash("❌ Please login first")
        return redirect(url_for('user_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    packages = []
    budget = destination = country = tier = None

    if request.method == 'POST':
        budget = request.form.get('budget')
        destination = request.form.get('destination')
        country = request.form.get('country')
        tier = request.form.get('package_tier')

        query = "SELECT * FROM packages WHERE is_active = 1"
        params = []

        if budget:
            query += " AND price <= %s"
            params.append(budget)

        if destination:
            query += " AND destination LIKE %s"
            params.append(f"%{destination}%")

        if country:
            query += " AND country LIKE %s"
            params.append(f"%{country}%")

        if tier:
            query += " AND package_tier = %s"
            params.append(tier)

        cursor.execute(query, tuple(params))
        packages = cursor.fetchall()

    else:
        # Show ALL packages
        cursor.execute("SELECT * FROM packages WHERE is_active = 1")
        packages = cursor.fetchall()

    cursor.close()
    conn.close()

    return render_template(
        'Find_Packages.html',
        packages=packages,
        budget=budget,
        destination=destination,
        country=country,
        tier=tier
    )

@app.route('/logout', methods=['GET', 'POST'])
def logout():

    role = session.get('role')

    session.clear()
    flash("✅ Logged Out Succesfully!")    
    
    if role == 'admin':
        return redirect(url_for('admin_login'))
    
    return redirect(url_for('user_login'))
    

if __name__ == '__main__':
    app.run(debug=True)