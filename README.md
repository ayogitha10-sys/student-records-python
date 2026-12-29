# Classroom | Student Record Management System

[**Launch Classroom in your browser**](https://ayogitha10-sys.github.io/student-records-python/)

The register renders immediately from Python-generated sample data. A local copy of Brython runs the interactive Python controls in the browser. No remote package downloads, account or server session required. Browser edits live in memory until refresh. Use fictional data and export before leaving. For SQLite persistence, run the local Streamlit edition below.

Try **Student profile** to compare a student with the class. Move the **What if?** slider to simulate a different pass rule. Restore the sample class when finished.

A teacher wants to know who needs help and in which subject. A class average alone can hide an individual low mark. This Python app keeps a searchable register, shows subject averages and flags any score below 40. All examples are fictional.

![Classroom dashboard with six sample records](dashboard.png)

## Run locally

Use CPython 3.11 or later with SQLite serialization support (tested with the local Anaconda installation). Open a terminal in the extracted folder. On Windows:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest -v
.\.venv\Scripts\python.exe -m streamlit run app.py --server.address 127.0.0.1
```

On macOS or Linux use python3 to create the environment and .venv/bin/python for the next three commands. Follow the local URL in the terminal. Ctrl+C stops the server. No API key required.

## Try the project in two minutes

1. Explore the sample class. Six students average 75.8%. Four pass and two need review. DSA has the lowest subject mean at 67.7%.
2. Search for Kabir. His average is 67.0 but DSA is 35. Choose Edit, explicitly select 102, change DSA to 40 and save. Expect five passes and an average of 68.7 for Kabir. The search filters the register only. Always check the selected roll before editing or deleting.
3. Add a fictional student, choose Review in the filter and export the visible results. Try a duplicate roll. The existing student should stay unchanged.
4. Select Delete and confirm the specific record. Reload the browser to start a fresh sample session.
5. Switch off sample mode to try persistent records. A local classroom.db file stores them separately. Add a fictional record, restart the app and switch off sample mode again.

## Learn from scratch

Start with [the lesson and interview guide](LESSON.md). Read records.py before app.py. Try changing the business rule only after you can explain the existing tests.

## Design and scope

Streamlit form → Python validation → SQLite → Pandas DataFrame → register, chart and CSV.

Sample changes use a separate in-memory database per session. The local file is shared by anyone who can access the same server. This is a single-user teaching project. No authentication, permissions, backup or audit trail is provided. Use fictional records only. Keep the database and exports out of Git. A public multi-user version needs isolated storage and access controls. The public edition uses browser_app.py and display.py with the same sample records and threshold as the local edition. Run python build.py after changes to regenerate docs/index.html. The bundled Brython 3.15.1 runtime is covered by docs/BRYTHON-LICENSE.txt.

Six unittest cases cover threshold updates, duplicate IDs, invalid inputs, deletion, persistence across connections and a Streamlit interaction sequence. The app uses descriptive statistics and deterministic rules. It does not train a model or run an autonomous agent.
