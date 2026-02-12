import sqlite3
import csv

conn = sqlite3.connect("database.db")
cursor = conn.cursor()

with open("questions.csv", "r") as file:
    reader = csv.DictReader(file)

    for row in reader:
        cursor.execute("""
        INSERT INTO questions
        (exam_id, question, option1, option2, option3, option4, answer)
        VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            row["exam_id"],
            row["question"],
            row["option1"],
            row["option2"],
            row["option3"],
            row["option4"],
            row["answer"],
        ))

conn.commit()
conn.close()

print("Questions imported from CSV!")
