"""
SQLite database connection and session management.
"""
import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "..", "aqi.db")

def dict_factory(cursor, row):
    d = {}
    for idx, col in enumerate(cursor.description):
        d[col[0]] = row[idx]
    return d

class Database:
    """
    Database connection manager for SQLite.
    """

    def __init__(self):
        self.conn = None

    def connect(self):
        """Initialize SQLite connection."""
        if self.conn is None:
            self.conn = sqlite3.connect(DB_PATH, check_same_thread=False)
            self.conn.row_factory = dict_factory
            self._init_db()
            print("Connected to SQLite database")
        return self.conn

    def _init_db(self):
        """Create tables if they don't exist."""
        cursor = self.conn.cursor()
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS aqi_readings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            location_id TEXT NOT NULL,
            location_name TEXT NOT NULL,
            aqi_value INTEGER NOT NULL,
            aqi_category TEXT NOT NULL,
            pm25 REAL,
            pm10 REAL,
            timestamp TEXT NOT NULL,
            created_at TEXT DEFAULT CURRENT_TIMESTAMP,
            updated_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
        ''')
        self.conn.commit()

    def disconnect(self):
        """Close database connection."""
        if self.conn:
            self.conn.close()
            self.conn = None
        print("Disconnected from SQLite database")

    def get_client(self):
        """Get database connection."""
        if self.conn is None:
            self.connect()
        return self.conn

# Global database instance
db = Database()

def get_db() -> Database:
    """Dependency for FastAPI routes to get database instance."""
    return db
