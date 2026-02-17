import sqlite3
import json
from datetime import datetime, timedelta
import os

DB_PATH = os.path.join(os.getcwd(), "data", "chat_history.db")

def init_chat_db():
    """Initialize the chat history database."""
    if not os.path.exists(os.path.dirname(DB_PATH)):
        os.makedirs(os.path.dirname(DB_PATH))
        
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Create users table
    c.execute('''CREATE TABLE IF NOT EXISTS users
                 (username TEXT PRIMARY KEY, password TEXT, full_name TEXT)''')
    
    # Create chat_sessions table
    c.execute('''CREATE TABLE IF NOT EXISTS chat_sessions
                 (session_id TEXT PRIMARY KEY, username TEXT, created_at TIMESTAMP)''')
    
    # Create messages table
    c.execute('''CREATE TABLE IF NOT EXISTS messages
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  session_id TEXT, 
                  role TEXT, 
                  content TEXT, 
                  timestamp TIMESTAMP)''')
    
    # Add a default test user if empty
    c.execute("SELECT count(*) FROM users")
    if c.fetchone()[0] == 0:
        c.execute("INSERT INTO users VALUES (?, ?, ?)", 
                 ("admin", "password", "Admin User"))
        c.execute("INSERT INTO users VALUES (?, ?, ?)", 
                 ("employee", "password", "John Doe"))
        print("Created default users: admin/password, employee/password")
    
    conn.commit()
    conn.close()
    
    # Run cleanup on startup
    cleanup_old_messages()

def cleanup_old_messages():
    """Delete messages older than 24 hours."""
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        # Calculate time 24 hours ago
        cutoff_time = datetime.now() - timedelta(hours=24)
        c.execute("DELETE FROM messages WHERE timestamp < ?", (cutoff_time,))
        deleted_count = c.rowcount
        if deleted_count > 0:
            print(f"🧹 Auto-cleanup: Removed {deleted_count} messages older than 24h.")
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Cleanup error: {e}")

def authenticate_user(username, password):
    """Check credentials."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT full_name FROM users WHERE username=? AND password=?", (username, password))
    result = c.fetchone()
    conn.close()
    return result[0] if result else None

def register_user(username, password, full_name):
    """Register a new user."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Check if user exists
    c.execute("SELECT username FROM users WHERE username=?", (username,))
    if c.fetchone():
        conn.close()
        return False, "Username already exists"
    
    try:
        c.execute("INSERT INTO users (username, password, full_name) VALUES (?, ?, ?)", 
                 (username, password, full_name))
        conn.commit()
        conn.close()
        return True, "Registration successful"
    except Exception as e:
        conn.close()
        return False, str(e)

def save_message(session_id, role, content):
    """Save a message to the database."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT INTO messages (session_id, role, content, timestamp) VALUES (?, ?, ?, ?)",
             (session_id, role, content, datetime.now()))
    conn.commit()
    conn.close()

def get_chat_history(session_id, limit=10):
    """Get recent chat history for context."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("SELECT role, content FROM messages WHERE session_id=? ORDER BY timestamp DESC LIMIT ?", 
             (session_id, limit))
    rows = c.fetchall()
    conn.close()
    # Return in chronological order (oldest first) for the LLM
    return [{"role": r[0], "content": r[1]} for r in reversed(rows)]

def clear_chat_history(session_id):
    """Clear history for a session."""
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("DELETE FROM messages WHERE session_id=?", (session_id,))
    conn.commit()
    conn.close()
