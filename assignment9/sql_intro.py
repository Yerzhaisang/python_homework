import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "db" / "magazines.db"


# Task 2: Create the four tables and their relationships.
def create_tables(conn):
    conn.execute("""
        CREATE TABLE IF NOT EXISTS publishers (
            publisher_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS magazines (
            magazine_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            publisher_id INTEGER NOT NULL REFERENCES publishers(publisher_id)
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS subscribers (
            subscriber_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            address TEXT NOT NULL
        )
    """)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            subscriber_id INTEGER NOT NULL REFERENCES subscribers(subscriber_id),
            magazine_id INTEGER NOT NULL REFERENCES magazines(magazine_id),
            expiration_date TEXT NOT NULL,
            PRIMARY KEY (subscriber_id, magazine_id)
        )
    """)


# Task 3: Insert rows only when their identifying values are new.
def add_publisher(conn, name):
    conn.execute("""
        INSERT INTO publishers (name) VALUES (?)
        ON CONFLICT (name) DO NOTHING
    """, (name,))
    return conn.execute(
        "SELECT publisher_id FROM publishers WHERE name = ?", (name,)
    ).fetchone()[0]


def add_magazine(conn, name, publisher_id):
    conn.execute("""
        INSERT INTO magazines (name, publisher_id) VALUES (?, ?)
        ON CONFLICT (name) DO NOTHING
    """, (name, publisher_id))
    return conn.execute(
        "SELECT magazine_id FROM magazines WHERE name = ?", (name,)
    ).fetchone()[0]


def add_subscriber(conn, name, address):
    existing = conn.execute(
        "SELECT subscriber_id FROM subscribers WHERE name = ? AND address = ?",
        (name, address),
    ).fetchone()
    if existing is not None:
        return existing[0]

    cursor = conn.execute(
        "INSERT INTO subscribers (name, address) VALUES (?, ?)",
        (name, address),
    )
    return cursor.lastrowid


def add_subscription(conn, subscriber_id, magazine_id, expiration_date):
    conn.execute("""
        INSERT INTO subscriptions (subscriber_id, magazine_id, expiration_date)
        VALUES (?, ?, ?)
        ON CONFLICT (subscriber_id, magazine_id) DO NOTHING
    """, (subscriber_id, magazine_id, expiration_date))


def populate_tables(conn):
    north = add_publisher(conn, "North Press")
    oak = add_publisher(conn, "Oak Publishing")
    river = add_publisher(conn, "River House")

    garden = add_magazine(conn, "Garden Notes", north)
    trail = add_magazine(conn, "Trail Journal", north)
    kitchen = add_magazine(conn, "Kitchen Monthly", oak)
    add_magazine(conn, "River Review", river)

    alex = add_subscriber(conn, "Alex Reed", "12 Oak Lane")
    sam = add_subscriber(conn, "Sam Lopez", "34 Pine Road")
    jordan = add_subscriber(conn, "Jordan Kim", "56 Maple Drive")

    add_subscription(conn, alex, garden, "2027-06-30")
    add_subscription(conn, alex, trail, "2027-09-30")
    add_subscription(conn, sam, garden, "2027-07-31")
    add_subscription(conn, jordan, kitchen, "2027-12-31")


# Task 4: Run the three queries and print every returned row.
def print_queries(conn):
    print("All subscribers")
    for row in conn.execute("SELECT * FROM subscribers"):
        print(row)

    print("\nMagazines sorted by name")
    for row in conn.execute("SELECT * FROM magazines ORDER BY name"):
        print(row)

    publisher = "North Press"
    print(f"\nMagazines published by {publisher}")
    for row in conn.execute("""
        SELECT magazines.magazine_id, magazines.name, publishers.name
        FROM magazines
        JOIN publishers ON magazines.publisher_id = publishers.publisher_id
        WHERE publishers.name = ?
        ORDER BY magazines.name
    """, (publisher,)):
        print(row)


def main():
    conn = None
    try:
        # Task 1: Connect to the database and close it when finished.
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA foreign_keys = 1")
        create_tables(conn)
        populate_tables(conn)
        conn.commit()
        print_queries(conn)
    except sqlite3.Error as error:
        if conn is not None:
            conn.rollback()
        raise SystemExit(f"Database error: {error}") from error
    finally:
        if conn is not None:
            conn.close()


if __name__ == "__main__":
    main()
