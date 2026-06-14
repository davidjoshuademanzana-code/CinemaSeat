import sqlite3
import os

DATABASE = "cinemaseat.db"

def get_connection():
    print("Current Folder:", os.getcwd())
    print("Database Path:", os.path.abspath(DATABASE))

    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn 