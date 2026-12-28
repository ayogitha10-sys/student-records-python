from pathlib import Path
import streamlit as st
from records import SAMPLE, SUBJECTS, connect, save, remove, report

st.set_page_config(page_title="Classroom | Student records", layout="wide")
st.caption("CLASSROOM     /     DAY 02                                      PYTHON   +   SQL   +   DSA")
st.title("Student records")
demo = st.toggle("Explore sample class", value=True)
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
    for col, label, value in zip(st.columns(4),
        ["Students", "Class average", "Passed", "Needs review"],
        [len(df), f"{means.mean():.1f}%", len(df)-review, review]):
        col.metric(label, value, border=True)
    st.info(f"{means.idxmin()} has the lowest class average at {means.min():.1f}%. "
            "A score below 40 in any subject flags a student for review.")

left, right = st.columns([2.2, 1], gap="large")
with left:
    roster, analysis = st.tabs(["Class register", "Subject analysis"])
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
with right:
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
st.caption("Sample changes last for this session. Switch off sample mode for a local SQLite file. Use fictional data only.")
db.close()

