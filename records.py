"""Student records and persistence, independent of the dashboard."""
import sqlite3
import pandas as pd

SUBJECTS = ["Python", "SQL", "DSA"]
PASS = 40
SAMPLE = [
    (101, "Mira Rao", 92, 85, 88),
    (102, "Kabir Shah", 76, 90, 35),
    (103, "Tara Das", 88, 93, 79),
    (104, "Aman Roy", 65, 72, 60),
    (105, "Sara Jain", 96, 89, 94),
    (106, "Ravi Sen", 74, 38, 50),
]


def connect(path):
    db = sqlite3.connect(path)
    db.execute("""CREATE TABLE IF NOT EXISTS students (
        id INTEGER PRIMARY KEY, name TEXT NOT NULL,
        python INTEGER NOT NULL CHECK(python BETWEEN 0 AND 100),
        sql INTEGER NOT NULL CHECK(sql BETWEEN 0 AND 100),
        dsa INTEGER NOT NULL CHECK(dsa BETWEEN 0 AND 100))""")
    return db


def save(db, roll, name, scores, edit=False):
    if type(roll) is not int or not 1 <= roll <= 999999:
        raise ValueError("Use a roll number from 1 to 999999.")
    name = name.strip()
    if not name or len(name) > 60:
        raise ValueError("Enter a name of 1 to 60 characters.")
    if len(scores) != 3 or any(type(x) is not int or not 0 <= x <= 100 for x in scores):
        raise ValueError("Enter three whole marks from 0 to 100.")
    with db:
        if edit:
            result = db.execute("UPDATE students SET name=?,python=?,sql=?,dsa=? WHERE id=?",
                                (name, *scores, roll))
            if not result.rowcount:
                raise ValueError("Record no longer exists.")
        else:
            try:
                db.execute("INSERT INTO students VALUES (?,?,?,?,?)", (roll, name, *scores))
            except sqlite3.IntegrityError as error:
                raise ValueError("That roll number already exists.") from error


def remove(db, roll):
    with db:
        return db.execute("DELETE FROM students WHERE id=?", (roll,)).rowcount


def report(db):
    df = pd.read_sql_query("SELECT * FROM students ORDER BY id", db)
    df.columns = ["Roll", "Student", *SUBJECTS]
    if not df.empty:
        df["Average"] = df[SUBJECTS].mean(axis=1).round(1)
        df["Status"] = df[SUBJECTS].min(axis=1).ge(PASS).map(
            {True: "Pass", False: "Review"})
    return df
