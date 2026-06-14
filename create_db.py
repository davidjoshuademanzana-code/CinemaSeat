import sqlite3

conn = sqlite3.connect("cinemaseat.db")

with open("seat.sql", "r", encoding="utf-8") as f:
    conn.executescript(f.read())

conn.commit()
conn.close()

print("Database initialized.") 