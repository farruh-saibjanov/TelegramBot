import sqlite3

conn = sqlite3.connect("queue.db", check_same_thread=False)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS queue (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER,
    profession TEXT,
    for_whom TEXT,
    name TEXT,
    phone TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
""")
conn.commit()


def add_user(user_id, profession, for_whom, name, phone):
    cursor.execute(
        "INSERT INTO queue (user_id, profession, for_whom, name, phone) VALUES (?, ?, ?, ?, ?)",
        (user_id, profession, for_whom, name, phone)
    )
    conn.commit()


def remove_user(user_id):
    cursor.execute("DELETE FROM queue WHERE user_id = ?", (user_id,))
    conn.commit()


def get_queue():
    cursor.execute("SELECT * FROM queue ORDER BY id")
    return cursor.fetchall()


def get_position(user_id):
    queue = get_queue()
    for i, user in enumerate(queue, start=1):
        if user[1] == user_id:
            return i
    return None


def get_next_user(profession):
    cursor.execute(
        "SELECT * FROM queue WHERE profession=? ORDER BY id LIMIT 1",
        (profession,)
    )
    user = cursor.fetchone()
    if user:
        cursor.execute("DELETE FROM queue WHERE id=?", (user[0],))
        conn.commit()
    return user
