CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name TEXT NOT NULL,
    email TEXT UNIQUE NOT NULL,
    password_pass TEXT NOT NULL,
    birthdate TEXT,
    age INTEGER,
    is_verified INTEGER DEFAULT 0
);

CREATE TABLE IF NOT EXISTS movies (
    movie_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    genre TEXT NOT NULL,
    duration_min INTEGER NOT NULL,
    rating TEXT NOT NULL,
    synopsis TEXT NOT NULL,
    price_standard REAL DEFAULT 250,
    price_imax REAL DEFAULT 450
);
 
CREATE TABLE IF NOT EXISTS cinema_halls (
    hall_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hall_type TEXT NOT NULL
);

INSERT INTO cinema_halls (hall_type) VALUES ('Standard');
INSERT INTO cinema_halls (hall_type) VALUES ('IMAX');

CREATE TABLE IF NOT EXISTS movie_schedules (
    schedule_id INTEGER PRIMARY KEY AUTOINCREMENT,
    movie_id INTEGER NOT NULL,
    hall_id INTEGER NOT NULL,
    show_date TEXT NOT NULL,
    show_time TEXT NOT NULL,
    price_standard REAL NOT NULL,
    price_imax REAL NOT NULL,
    FOREIGN KEY(movie_id) REFERENCES movies(movie_id),
    FOREIGN KEY(hall_id) REFERENCES cinema_halls(hall_id)
);

CREATE TABLE IF NOT EXISTS seats (
    seat_id INTEGER PRIMARY KEY AUTOINCREMENT,
    hall_id INTEGER NOT NULL,
    row_label TEXT NOT NULL,
    seat_number INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS reserved_seats (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER,
    seat_id INTEGER,
    schedule_id INTEGER,
    seat_price REAL
);

CREATE TABLE IF NOT EXISTS reservations (
    reservation_id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    schedule_id INTEGER,
    total_tickets INTEGER,
    total_amount REAL,
    status_st TEXT
);

CREATE TABLE IF NOT EXISTS transactions (
    transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER NOT NULL,
    payment_method TEXT NOT NULL,
    amount_paid REAL NOT NULL,
    payment_status TEXT DEFAULT 'PAID',
    paid_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(reservation_id) REFERENCES reservations(reservation_id)
);

CREATE TABLE IF NOT EXISTS booking_references (
    reference_id INTEGER PRIMARY KEY AUTOINCREMENT,
    reservation_id INTEGER,
    reference_code TEXT
);

CREATE TABLE IF NOT EXISTS upcoming_movies (
    upcoming_id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT,
    genre TEXT,
    expected_release TEXT
);

INSERT INTO seats (hall_id, row_label, seat_number)
VALUES
-- Row A
(1,'A',1),(1,'A',2),(1,'A',3),(1,'A',4),(1,'A',5),
(1,'A',6),(1,'A',7),(1,'A',8),(1,'A',9),(1,'A',10),

-- Row B
(1,'B',1),(1,'B',2),(1,'B',3),(1,'B',4),(1,'B',5),
(1,'B',6),(1,'B',7),(1,'B',8),(1,'B',9),(1,'B',10),

-- Row C
(1,'C',1),(1,'C',2),(1,'C',3),(1,'C',4),(1,'C',5),
(1,'C',6),(1,'C',7),(1,'C',8),(1,'C',9),(1,'C',10),

-- Row D
(1,'D',1),(1,'D',2),(1,'D',3),(1,'D',4),(1,'D',5),
(1,'D',6),(1,'D',7),(1,'D',8),(1,'D',9),(1,'D',10),

-- Row E
(1,'E',1),(1,'E',2),(1,'E',3),(1,'E',4),(1,'E',5),
(1,'E',6),(1,'E',7),(1,'E',8),(1,'E',9),(1,'E',10),

-- Row F
(1,'F',1),(1,'F',2),(1,'F',3),(1,'F',4),(1,'F',5),
(1,'F',6),(1,'F',7),(1,'F',8),(1,'F',9),(1,'F',10);

INSERT INTO seats (hall_id, row_label, seat_number)
VALUES
-- Row A
(2,'A',1),(2,'A',2),(2,'A',3),(2,'A',4),(2,'A',5),
(2,'A',6),(2,'A',7),

-- Row B
(2,'B',1),(2,'B',2),(2,'B',3),(2,'B',4),(2,'B',5),
(2,'B',6),(2,'B',7),

-- Row C
(2,'C',1),(2,'C',2),(2,'C',3),(2,'C',4),(2,'C',5),
(2,'C',6),(2,'C',7),

-- Row D
(2,'D',1),(2,'D',2),(2,'D',3),(2,'D',4),(2,'D',5),
(2,'D',6),(2,'D',7),

-- Row E
(2,'E',1),(2,'E',2),(2,'E',3),(2,'E',4),(2,'E',5),
(2,'E',6),(2,'E',7);

INSERT INTO movies (title, genre, duration_min, rating, synopsis, price_standard, price_imax)
VALUES
('Avengers: Nexus War', 'Action/Sci-Fi', 148, 'PG-13',
 'The Avengers face a multiverse collapse threatening all realities.',
 250, 450),

('The Last Heist', 'Action/Thriller', 122, 'R',
 'A retired thief is forced back for one final impossible robbery.',
 220, 400),

('Dreamscape', 'Fantasy/Adventure', 135, 'PG',
 'A girl discovers she can enter and reshape dreams.',
 200, 380),

('Neon City', 'Cyberpunk/Sci-Fi', 140, 'PG-13',
 'A hacker uncovers a dark AI controlling the city.',
 260, 480);

INSERT INTO movie_schedules (movie_id, hall_id, show_date, show_time, price_standard, price_imax)
VALUES

-- Avengers: Nexus War (movie_id = 1)
(1, 1, '2026-06-15', '10:00', 250, 450),
(1, 2, '2026-06-15', '13:30', 250, 450),
(1, 1, '2026-06-15', '18:00', 250, 450),

-- The Last Heist (movie_id = 2)
(2, 1, '2026-06-15', '11:00', 220, 400),
(2, 2, '2026-06-15', '15:00', 220, 400),
(2, 1, '2026-06-15', '20:00', 220, 400),

-- Dreamscape (movie_id = 3)
(3, 1, '2026-06-15', '09:30', 200, 380),
(3, 2, '2026-06-15', '14:00', 200, 380),
(3, 1, '2026-06-15', '17:30', 200, 380),

-- Neon City (movie_id = 4)
(4, 1, '2026-06-15', '12:00', 260, 480),
(4, 2, '2026-06-15', '16:00', 260, 480),
(4, 1, '2026-06-15', '21:00', 260, 480);

INSERT INTO upcoming_movies (title, genre, expected_release)
VALUES
('Galaxy Reborn', 'Sci-Fi/Adventure', '2026-08-15'),

('Haunted Code', 'Horror/Tech', '2026-09-01'),

('Kingdom of Ashes', 'Fantasy/Drama', '2026-10-10'),

('Velocity X', 'Action/Racing', '2026-11-05');

