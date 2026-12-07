
import sqlite3

# Connect to SQLite database
conn = sqlite3.connect('example.db')

# Create cursor
cursor = conn.cursor()

# Create users table
cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT,
        age INTEGER
    )
""")

cursor.execute("alter table users add column phone text")
# Save changes
conn.commit()

# Close connection
conn.close()
