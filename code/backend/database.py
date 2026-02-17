import sqlite3
import os
from datetime import datetime

DB_PATH = os.path.join(os.getcwd(), "data", "smarthr.db")

def init_db():
    """
    Initializes the SQLite database.
    """
    if not os.path.exists(os.path.dirname(DB_PATH)):
        os.makedirs(os.path.dirname(DB_PATH))
        
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    # Create audit_logs table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS audit_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT,
            user_id TEXT,
            query TEXT,
            response TEXT,
            source_docs TEXT
        )
    ''')
    
    # Create users table (basic)
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            role TEXT
        )
    ''')
    
    conn.commit()
    conn.close()

def log_query(user_id: str, query: str, response: str, source_docs: str):
    """
    Logs a user query and response.
    """
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    
    timestamp = datetime.now().isoformat()
    
    cursor.execute('''
        INSERT INTO audit_logs (timestamp, user_id, query, response, source_docs)
        VALUES (?, ?, ?, ?, ?)
    ''', (timestamp, user_id, query, response, source_docs))
    
    conn.commit()
    conn.close()

    