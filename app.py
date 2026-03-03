from flask import Flask, render_template, request, redirect, url_for, session, flash
import sqlite3
import os
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = 'smart_room_secret_key' # Change this for production
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['ALLOWED_EXTENSIONS'] = {'png', 'jpg', 'jpeg', 'gif'}

# Ensure upload folder exists
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

# Database helper functions
def init_db():
    db_path = os.path.join('database', 'smart_room.db')
    schema_path = os.path.join('database', 'schema.sql')
    if not os.path.exists('database'):
        os.makedirs('database')
    if not os.path.exists(db_path):
        conn = sqlite3.connect(db_path)
        with open(schema_path, 'r') as f:
            conn.executescript(f.read())
        conn.commit()
        conn.close()
        print("Database initialized automatically.")

def get_db_connection():
    init_db()  # Ensure DB is ready
    conn = sqlite3.connect(os.path.join('database', 'smart_room.db'))
    conn.row_factory = sqlite3.Row
    return conn

# Helper to check allowed file extensions
def allowed_file(filename):
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in app.config['ALLOWED_EXTENSIONS']

# --- ROUTES ---

@app.route('/')
def index():
    """Render the homepage with featured information."""
    return render_template('index.html')

@app.route('/contact')
def contact():
    """Render the generic contact page for support."""
    return render_template('contact.html')

# --- AUTHENTICATION ---

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Handle user registration for both Owners and Seekers."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password'] # Note: In production, passwords should be hashed (e.g., pbkdf2)
        full_name = request.form['full_name']
        role = request.form['role']
        contact = request.form['contact']
        
        db = get_db_connection()
        try:
            db.execute("INSERT INTO users (username, password, full_name, role, contact) VALUES (?, ?, ?, ?, ?)",
                       (username, password, full_name, role, contact))
            db.commit()
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash("Username already exists.", "danger")
        finally:
            db.close()
            
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    """Authenticate users and establish a session."""
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        db = get_db_connection()
        user = db.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, password)).fetchone()
        db.close()
        
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['full_name'] = user['full_name']
            session['role'] = user['role']
            flash(f"Welcome back, {user['full_name']}!", "success")
            return redirect(url_for('index'))
        else:
            flash("Invalid username or password.", "danger")
            
    return render_template('login.html')

@app.route('/logout')
def logout():
    """Clear session data and logout the user."""
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('login'))

# --- OWNER FEATURES ---

@app.route('/dashboard')
def dashboard():
    """Owner dashboard showing their listings and received messages."""
    if 'user_id' not in session or session['role'] != 'Owner':
        return redirect(url_for('login'))
    
    db = get_db_connection()
    rooms = db.execute("SELECT * FROM rooms WHERE owner_id = ?", (session['user_id'],)).fetchall()
    
    # Fetch messages for all rooms owned by this user
    messages = db.execute("""
        SELECT m.*, r.title as room_title 
        FROM messages m 
        JOIN rooms r ON m.room_id = r.id 
        WHERE r.owner_id = ? 
        ORDER BY m.sent_at DESC
    """, (session['user_id'],)).fetchall()
    
    db.close()
    return render_template('dashboard.html', rooms=rooms, messages=messages)

@app.route('/add_room', methods=['GET', 'POST'])
def add_room():
    """Allow owners to list new rental units."""
    if 'user_id' not in session or session['role'] != 'Owner':
        return redirect(url_for('login'))
        
    if request.method == 'POST':
        title = request.form['title']
        rent = request.form['rent']
        location = request.form['location']
        room_type = request.form['room_type']
        facilities = ",".join(request.form.getlist('facilities'))
        description = request.form['description']
        
        # Handle file upload for room images
        image_path = None
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_path = f"uploads/{filename}"
                
        db = get_db_connection()
        db.execute("INSERT INTO rooms (owner_id, title, rent, location, room_type, facilities, image_path, description) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                   (session['user_id'], title, rent, location, room_type, facilities, image_path, description))
        db.commit()
        db.close()
        flash("Room listed successfully!", "success")
        return redirect(url_for('dashboard'))
        
    return render_template('add_room.html')

@app.route('/edit_room/<int:id>', methods=['GET', 'POST'])
def edit_room(id):
    """Edit existing room listings."""
    if 'user_id' not in session or session['role'] != 'Owner':
        return redirect(url_for('login'))
        
    db = get_db_connection()
    room = db.execute("SELECT * FROM rooms WHERE id = ? AND owner_id = ?", (id, session['user_id'])).fetchone()
    
    if not room:
        db.close()
        flash("Room not found or unauthorized.", "danger")
        return redirect(url_for('dashboard'))
        
    if request.method == 'POST':
        title = request.form['title']
        rent = request.form['rent']
        location = request.form['location']
        room_type = request.form['room_type']
        facilities = ",".join(request.form.getlist('facilities'))
        description = request.form['description']
        
        image_path = room['image_path']
        if 'image' in request.files:
            file = request.files['image']
            if file and allowed_file(file.filename):
                filename = secure_filename(file.filename)
                file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
                image_path = f"uploads/{filename}"
        
        db.execute("UPDATE rooms SET title=?, rent=?, location=?, room_type=?, facilities=?, image_path=?, description=? WHERE id=?",
                   (title, rent, location, room_type, facilities, image_path, description, id))
        db.commit()
        db.close()
        flash("Room updated successfully!", "success")
        return redirect(url_for('dashboard'))
        
    db.close()
    return render_template('edit_room.html', room=room)

@app.route('/delete_room/<int:id>')
def delete_room(id):
    """Delete a room listing after owner confirmation."""
    if 'user_id' not in session or session['role'] != 'Owner':
        return redirect(url_for('login'))
        
    db = get_db_connection()
    db.execute("DELETE FROM rooms WHERE id = ? AND owner_id = ?", (id, session['user_id']))
    db.commit()
    db.close()
    flash("Room deleted successfully.", "info")
    return redirect(url_for('dashboard'))

# --- SEEKER FEATURES ---

@app.route('/search')
def search():
    """Search for rooms with filters for location, budget, and type."""
    location = request.args.get('location', '')
    max_rent = request.args.get('max_rent', 1000000)
    room_type = request.args.get('room_type', '')
    
    query = "SELECT * FROM rooms WHERE rent <= ?"
    params = [max_rent]
    
    if location:
        query += " AND location LIKE ?"
        params.append(f'%{location}%')
    if room_type:
        query += " AND room_type = ?"
        params.append(room_type)
        
    db = get_db_connection()
    rooms = db.execute(query, params).fetchall()
    db.close()
    
    return render_template('search.html', rooms=rooms)

@app.route('/room/<int:id>', methods=['GET', 'POST'])
def room_details(id):
    """View specific room details and send inquiries to the owner."""
    db = get_db_connection()
    room = db.execute("SELECT rooms.*, users.full_name, users.contact FROM rooms JOIN users ON rooms.owner_id = users.id WHERE rooms.id = ?", (id,)).fetchone()
    
    if not room:
        db.close()
        flash("Room not found.", "danger")
        return redirect(url_for('search'))
        
    if request.method == 'POST':
        sender_name = request.form['sender_name']
        sender_contact = request.form['sender_contact']
        message_text = request.form['message_text']
        
        db.execute("INSERT INTO messages (room_id, sender_name, sender_contact, message_text) VALUES (?, ?, ?, ?)",
                   (id, sender_name, sender_contact, message_text))
        db.commit()
        flash("Message sent to owner!", "success")
        db.close()
        return redirect(url_for('room_details', id=id))

    db.close()
    return render_template('room_details.html', room=room)

if __name__ == '__main__':
    # Initializing uploads directory
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    # The application entry point
    app.run(debug=True)
