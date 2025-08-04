# database.py
import sqlite3
import hashlib
import pickle

DB_FILE = "utilisateurs.db"

def init_db():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS users (
                 id INTEGER PRIMARY KEY AUTOINCREMENT,
                 username TEXT UNIQUE,
                 email TEXT,
                 password TEXT,
                 face BLOB)''')
    conn.commit()
    conn.close()

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def add_user(username, email, password, face_descriptor):
    try:
        conn = sqlite3.connect(DB_FILE)
        c = conn.cursor()
        hashed_pw = hash_password(password)
        face_blob = pickle.dumps(face_descriptor)
        c.execute("INSERT INTO users (username, email, password, face) VALUES (?, ?, ?, ?)",
                  (username, email, hashed_pw, face_blob))
        conn.commit()
        conn.close()
        return True
    except Exception as e:
        return False

def verify_user(username, password):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    hashed_pw = hash_password(password)
    c.execute("SELECT * FROM users WHERE username = ? AND password = ?", (username, hashed_pw))
    user = c.fetchone()
    conn.close()
    if user:
        return True, {'id': user[0], 'username': user[1], 'email': user[2]}
    return False, None

def username_exists(username):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT * FROM users WHERE username = ?", (username,))
    user = c.fetchone()
    conn.close()
    return user is not None

def face_exists(face_data):
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT face FROM users")
    for (face_blob,) in c.fetchall():
        if face_blob:
            stored_face = pickle.loads(face_blob)
            if face_data == stored_face:
                return True
    conn.close()
    return False

def get_all_faces():
    conn = sqlite3.connect(DB_FILE)
    c = conn.cursor()
    c.execute("SELECT id, username, face FROM users")
    rows = c.fetchall()
    conn.close()
    return rows

def get_user_by_face(face_data):
    import face
    candidates = get_all_faces()
    for user_id, username, face_blob in candidates:
        if face_blob:
            stored_face = pickle.loads(face_blob)
            if face.compare_faces(face_data, stored_face):
                return {'id': user_id, 'username': username}
    return None
