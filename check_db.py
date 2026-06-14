import sqlite3

conn = sqlite3.connect("cinemaseat.db")
cursor = conn.cursor()

cursor.execute("SELECT movie_id, title FROM movies")

for movie in cursor.fetchall():
    print(movie)

conn.close()  