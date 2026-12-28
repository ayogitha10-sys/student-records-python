from pathlib import Path
import streamlit as st
from records import SAMPLE, SUBJECTS, connect, save, remove, report

import sys

web = sys.platform == "emscripten"
st.set_page_config(page_title="Classroom | Student records", page_icon="🎓", layout="wide")
heading, tools = st.columns([2, 1])
with heading:
    st.markdown(":violet-background[ **CLASSROOM** ]   /   **Learning analytics**")
    st.title("Class overview")
    st.caption("Python   ·   SQL   ·   Data structures and algorithms")
with tools:
    demo = st.toggle("Explore sample class", value=True)
    st.caption("Private session · Export before refreshing" if web else "Try fictional data or switch to your saved class.")
if demo:
    if "sample" not in st.session_state:
        sample = connect(":memory:")
        with sample:
            sample.executemany("INSERT INTO students VALUES (?,?,?,?,?)", SAMPLE)
        st.session_state.sample = sample.serialize()
    db = connect(":memory:")
    db.deserialize(st.session_state.sample)
else:
    db = connect(Path(__file__).with_name("classroom.db"))
df = report(db)
if message := st.session_state.pop("notice", None):
    st.success(message)


def finish(message):
    if demo:
        st.session_state.sample = db.serialize()
    db.close()
    st.session_state.notice = message
    st.rerun()


if not df.empty:
    means = df[SUBJECTS].mean()
    review = int((df.Status == "Review").sum())
    for col, label, value, color, icon in zip(st.columns(4),
        ["Students", "Class average", "Passed", "Needs review"],
        [len(df), f"{means.mean():.1f}%", len(df)-review, review],
        ["violet","blue","green","orange"], ["groups","monitoring","task_alt","flag"]):
        col.metric(f":{color}[:material/{icon}: **{label}**]", value, border=True)
    st.info(f"{means.idxmin()} has the lowest class average at {means.min():.1f}%. "
            "A score below 40 in any subject flags a student for review.")

left, right = st.columns([2, 1], gap="medium")
with left.container(border=True):
    roster, analysis, focus, scenario = st.tabs(["Class register", "Subject analysis", "Student profile", "What if?"])
    with roster:
        if df.empty:
            st.info("Add your first student using the form.")
        else:
            a, b = st.columns([2, 1])
            query = a.text_input("Find a student", placeholder="Name or roll number").strip()
            status = b.selectbox("Result", ["All students", "Pass", "Review"])
            view = df[df.Student.str.contains(query, case=False, regex=False) |
                      (df.Roll.astype(str) == query)]
            if status != "All students":
                view = view[view.Status == status]
            st.dataframe(view, hide_index=True, width="stretch",
                         column_config={"Average": st.column_config.ProgressColumn(
                             "Average", min_value=0, max_value=100, format="%.1f")})
            st.caption(f"Showing {len(view)} of {len(df)} students · Summary cards cover the whole class.")
            safe = view.copy()
            safe["Student"] = safe.Student.str.replace(r"^([=+@-])", r"'\1", regex=True)
            st.download_button("Download results", safe.to_csv(index=False), "results.csv","text/csv")
    with analysis:
        if not df.empty:
            st.subheader("Average marks by subject")
            st.bar_chart(means.rename("Mean marks"), horizontal=True, color="#087F73")
            st.write("Students below 40 by subject")
            st.dataframe((df[SUBJECTS] < 40).sum().rename("Count"))
        else:
            st.write("Add a record to see subject averages.")
    with focus:
        if not df.empty:
            chosen = st.selectbox("Choose a student", df.Roll.tolist(), index=min(1,len(df)-1),
                format_func=lambda n: f"{n} · {df.loc[df.Roll == n, 'Student'].iloc[0]}")
            person = df[df.Roll == chosen].iloc[0]
            st.subheader(f"{person.Student}  ·  {person.Average:.1f}%")
            for subject in SUBJECTS:
                mark = int(person[subject])
                st.progress(mark, text=f"{subject}   ·   {mark}/100   ·   {mark-means[subject]:+.1f} vs class average")
            gaps = [f"{subject} (+{40-person[subject]})" for subject in SUBJECTS if person[subject]<40]
            if gaps:
                st.warning("Points needed to reach 40: " + ", ".join(gaps))
            else:
                st.success("All three marks meet the minimum.")
        else:
            st.write("Add a student to view their profile.")
    with scenario:
        threshold = st.slider("Minimum mark per subject", 0, 100, 40)
        st.caption("Explore a different passing rule. Saved marks and the register stay unchanged.")
        if not df.empty:
            qualifies = df[SUBJECTS].min(axis=1) >= threshold
            st.metric("Projected pass rate", f"{qualifies.mean():.1%}", f"{int(qualifies.sum()) - (len(df)-review):+d} students vs current rule")
            st.progress(float(qualifies.mean()))
            st.write("Students below the selected minimum")
            st.dataframe(df.loc[~qualifies, ["Student", *SUBJECTS]], hide_index=True)
with right.container(border=True):
    st.subheader("Manage records")
    action = st.radio("Action", ["Add", "Edit", "Delete"] if not df.empty else ["Add"],
                      horizontal=True, label_visibility="collapsed")
    mode = "sample" if demo else "local"
    roll = None
    if action != "Add":
        roll = st.selectbox("Select record", df.Roll.tolist(), format_func=lambda n:
            f"{n} · {df.loc[df.Roll == n, 'Student'].iloc[0]}", key=mode+action)
        row = df[df.Roll == roll].iloc[0]
    if action == "Delete":
        confirm = st.checkbox(f"Remove {row.Student} (#{roll})", key=f"{mode}-{roll}")
        if st.button("Delete record", disabled=not confirm):
            remove(db, int(roll))
            finish("Record removed.")
    else:
        prefix = f"{mode}-{action}-{roll}"
        with st.form(prefix, clear_on_submit=False):
            if action == "Add":
                roll = st.number_input("Roll number", 1, 999999,
                    int(df.Roll.max())+1 if not df.empty and df.Roll.max()<999999 else 1,key=prefix+"id")
            name = st.text_input("Student name", "" if action=="Add" else row.Student,
                                 max_chars=60,key=prefix+"name")
            marks = [col.number_input(subject, 0, 100,
                     0 if action=="Add" else int(row[subject]),key=prefix+subject)
                     for col,subject in zip(st.columns(3),SUBJECTS)]
            if st.form_submit_button("Save student", type="primary"):
                try:
                    save(db, int(roll), name, marks, action=="Edit")
                except ValueError as error:
                    st.error(str(error))
                else:
                    finish(f"Saved {name.strip()} (#{roll}).")
with st.expander("How to explore Classroom"):
    st.write("Open Student profile and select Kabir. His average is 67, but DSA is 35. Try changing his DSA score to 40 under Edit. Compare the pass count, or use What if? to simulate a new threshold.")
    st.write("The register checks each subject against 40. Search and export apply to the visible rows. Use fictional data only.")
    st.write("Reloading resets both browser workspaces." if web else "Switch off sample mode for a local SQLite file.")
    st.markdown("[View Python code and tests](https://github.com/ayogitha10-sys/student-records-python)")
if demo and st.button("Restore sample class"):
    st.session_state.clear()
    st.rerun()
db.close()

