
import sqlite3

# Connect to SQLite database
conn = sqlite3.connect('example.db')

# Create cursor
cursor = conn.cursor()

users = [
    (1,"Umang Ramani","23","0221112218"),
    (2,"Dhruv Patel","25","0221112219"),
    (3,"Ronit Balar","21","0221112220"),
    (4,"Jay Patel","27","0221112221")
]


cursor.executemany("""
     insert into users(id,name,age,phone)
        values(?,?,?,?)
""",users)

cursor.execute("select name, age, phone from users order by id")

for row in cursor.fetchall():
    print(row)

conn.commit()
conn.close()