# Day 2 | From one student to a class dashboard

## 1. Build the smallest version by hand

Type this into your own practice.py file, predict the output, then run python practice.py.

```python
student = {"roll": 102, "name": "Kabir", "marks": [76, 90, 35]}
total = 0
for mark in student["marks"]:
    total += mark
average = total / len(student["marks"])
if min(student["marks"]) >= 40:
    status = "Pass"
else:
    status = "Review"
print(student["name"], average, status)
```

A variable gives a value a name. A dictionary pairs keys with values. The roll is an integer, the name a string and the marks a list of integers. The for loop visits each mark. The running total goes from 0 to 76, 166 and 201. Division returns a float, 67.0. The comparison returns a Boolean. The smallest mark is 35, so the output is Kabir 67.0 Review. Change 35 to 40 and rerun. Predict why the new result is Pass even though one mark equals the boundary.

## 2. Turn repeated work into a function

```python
def evaluate(marks):
    if len(marks) != 3:
        raise ValueError("Three marks required")
    return round(sum(marks) / len(marks), 1), min(marks) >= 40

average, passed = evaluate([76, 90, 35])
```

def defines a function, marks is its parameter and the list supplied by the caller is an argument. return sends a pair of results back. The caller unpacks the tuple. print only displays a value. The real app validates the number, type and range of marks in save and calculates results for all students in report.

## 3. Trace the actual files

- records.py holds the rules. SUBJECTS defines the column order. SAMPLE is a list of tuples, one tuple per fictional student. PASS is a shared threshold.
- connect opens SQLite and creates the students table if missing. A row is one student. Columns are roll, name and three integer marks. SQLite is embedded, so there is no database server to configure.
- save strips outer spaces and checks the name, roll and three marks. any stops at the first invalid mark. The star in *scores expands three numbers into three SQL parameters. edit defaults to False. The insert branch catches a duplicate key and raises a readable ValueError.
- remove deletes by primary key and returns the number of affected rows. The UI asks for confirmation. A database transaction commits on success and rolls back on an exception. Closing a connection is separate.
- report reads a table into a Pandas DataFrame. df[SUBJECTS] selects numeric columns. mean(axis=1) goes across each row. min(axis=1).ge(40) checks every subject using the lowest score. map converts Boolean values into labels. The displayed average is rounded to one decimal place.
- app.py draws controls with Streamlit. st.form batches fields until submission. Streamlit reruns the script after interactions. finish saves the demo database as bytes in session state, closes the connection, sets a message and reruns the dashboard.
- zip pairs four columns with four labels and values. A list comprehension creates one input per subject. There is no while loop waiting for clicks because Streamlit manages interactions.
- Search compares the typed roll exactly or finds a case-insensitive literal name fragment. A Boolean mask keeps matching rows. The class metrics use the original table. Export uses the filtered table.

## 4. What happened to HTML and CSS?

HTML describes browser elements such as forms and tables. CSS controls appearance and spacing. Streamlit supplies those layers. st.columns divides the screen, st.metric draws summary cards, st.dataframe renders the table and st.bar_chart plots subject averages. You write Python. There is no hand-written JavaScript, HTML or CSS in this version. SQL is the query language used from Python to communicate with SQLite.

## 5. CRUD and the database

| User action | Database operation | Why it matters |
|---|---|---|
| Add | INSERT | Creates one row |
| Read | SELECT | Retrieves records |
| Edit | UPDATE ... WHERE id=? | Changes just one student |
| Delete | DELETE ... WHERE id=? | Removes just one student |

A primary key identifies one row. Two students may share a name. Parameters bind values separately from SQL text so a name like D'Souza is handled correctly. Never remove the WHERE clause from a targeted edit or delete.

## 6. Interview questions with model answers

1. **Tell me about your project.** I built a Python register that lets a teacher maintain records and spot subject-level difficulties. SQLite stores marks, Pandas calculates results and Streamlit provides the interface. I tested boundary cases and persistence.
2. **Why Python?** I can practise data structures, file-backed storage, analysis and interface development in the same ecosystem.
3. **Why SQLite over CSV?** SQLite enforces unique IDs and supports targeted updates and transactions without rewriting a CSV manually.
4. **Why use a roll number?** It remains stable when names are duplicated or corrected. This version assumes one class with unique roll numbers.
5. **Why calculate the average on demand?** Storing it separately could leave a stale average after an edit. Marks are the source of truth.
6. **Why does 100, 100, 39 need review?** A high mean can hide a weak subject. The demo rule requires every mark to reach 40. It is a design assumption, not a universal grading policy.
7. **What does axis mean?** axis=1 calculates across subjects for one student. The default column mean calculates a subject average across students.
8. **How do you deal with missing marks?** The current app requires three scores and displays zero by default. Zero counts as a real mark. To support absences I would model missing values explicitly and define a separate incomplete status.
9. **What is the time complexity?** For n students and three fixed subjects the in-memory report and name scan take linear time for bounded name lengths. The table takes linear memory. A primary-key lookup can use a SQLite tree index, but this dashboard currently loads all rows.
10. **Why not use a dictionary for everything?** A dictionary is useful for quick in-memory lookups. SQLite adds persistence, integrity constraints and transactions across sessions.
11. **How would you support more subjects?** Separate students, subjects and marks into linked tables. Use a unique student, subject and assessment combination.
12. **How would you test it?** Test 39 versus 40, 0 and 100, duplicate rolls, blank names, missing scores, edits, deletes and reopening a saved database. UI tests check the workflow that connects them.
13. **What makes it data science?** It demonstrates preparation, aggregation and descriptive analysis. There is no predictive model. Six sample records are insufficient for generalizing about students.
14. **How might an agent help later?** Give it a read-only tool returning aggregate subject statistics. Require it to cite the numbers and let a teacher review suggestions. Keep student records and grading changes outside its permissions.
15. **What would you change for production?** Add authentication, access checks, audit history, backups, migrations, pagination and tests for simultaneous edits. Keep private data off public demos.

## 7. Practice before reading the source again

- Beginner: write a function that returns which subjects are below 40. Try [39, 40, 12]. Expect Python and DSA.
- DSA: build a dictionary keyed by roll number. Compare a single lookup with scanning a list. What happens if two records share a key?
- Data analysis: calculate the pass percentage using the original six rows. Expect 66.7%. Explain why it differs from the 75.8% mean.
- Testing: add a test that updates a nonexistent roll and checks for ValueError.
- Interview drill: show Kabir before and after the edit. Explain what changed, which calculation produced it and how you verified it.
