from browser import document as doc, window

rows = list(SAMPLE)
visible = []
editing = None
spaces = {"Sample class": rows, "My class": []}


def render(event=None):
    global visible
    doc["stats"].html = summary(rows)
    q = doc["search"].value.lower().strip()
    mode = doc["result"].value
    visible = [r for r in rows if (q in r[1].lower() or q == str(r[0]))
               and mode in ("All students", "Pass" if min(r[2:]) >= PASS else "Review")]
    doc["register"].html = table(visible)
    doc["export"].disabled = not visible
    for key in ["person","target"]:
        old = doc[key].value
        doc[key].html = "".join(f'<option value="{r[0]}">{r[0]} · {esc(r[1])}</option>' for r in rows)
        if any(str(r[0]) == old for r in rows):
            doc[key].value = old
        elif key == "person" and len(rows)>1:
            doc[key].selectedIndex = 1
    doc["analysis"].html = bars([sum(r[i] for r in rows)/len(rows) for i in range(2,5)]) if rows else "No records"
    profile()
    simulate()


def selected(key):
    return next((r for r in rows if str(r[0]) == doc[key].value), None)


def profile(event=None):
    r = selected("person")
    if r is None:
        doc["detail"].text = "No records"
        return
    gaps = [f"{k} needs {PASS-v} more points" for k,v in zip(SUBJECTS,r[2:]) if v<PASS]
    diff = [f"{k} {v-sum(x[i] for x in rows)/len(rows):+.1f}" for i,(k,v) in enumerate(zip(SUBJECTS,r[2:]),2)]
    doc["detail"].html = f"<h3>{esc(r[1])} · {sum(r[2:])/3:.1f}%</h3>"+bars(r[2:])+"Compared with class mean · "+", ".join(diff)+"<p>"+(", ".join(gaps) or "All subjects passed")+"</p>"


def simulate(event=None):
    t = int(doc["threshold"].value)
    below = [r for r in rows if min(r[2:])<t]
    n = len(rows)
    doc["projection"].html = f"<h3>Minimum {t} · {(n-len(below))/max(1,n):.1%} projected pass rate</h3>" + ("Below this minimum: "+", ".join(esc(r[1]) for r in below) if below else "")


def form(event=None):
    global editing
    action = doc["action"].value
    doc["target"].hidden = action == "Add"
    editing = None if action == "Add" else selected("target")
    doc["roll"].disabled = action != "Add"
    doc["fields"].hidden = action == "Delete"
    doc["submit"].text = "Delete student" if action=="Delete" else "Save student"
    values = editing or [max([r[0] for r in rows]+[0])+1,"",0,0,0]
    for k,v in zip(keys,values):
        doc[k].value = str(v)
    doc["notice"].text = ""


def submit(event):
    event.preventDefault()
    action = doc["action"].value
    if action != "Add" and not editing:
        doc["notice"].text = "Choose an existing record."
        return
    if action == "Delete":
        if not window.confirm(f"Delete {editing[1]}?"):
            return
        rows.remove(editing)
    else:
        name = doc["name"].value.strip()
        if not name:
            doc["notice"].text = "Enter a student name."
            return
        roll = int(float(doc["roll"].value))
        if action=="Add" and any(r[0]==roll for r in rows):
            doc["notice"].text = "That roll number already exists."
            return
        record = (roll,name,*[int(float(doc[k].value)) for k in keys[2:]])
        if editing:
            rows[rows.index(editing)] = record
        else:
            rows.append(record)
        rows.sort(key=lambda r:r[0])
    reset_filters()
    doc["notice"].text = "Record deleted." if action=="Delete" else "Student saved."


def reset_filters():
    doc["search"].value = ""
    doc["result"].selectedIndex = 0
    render()
    form()


def switch(event):
    global rows
    rows = spaces[doc["space"].value]
    doc["action"].selectedIndex = 0
    reset_filters()


def restore(event):
    spaces["Sample class"] = list(SAMPLE)
    doc["space"].selectedIndex = 0
    doc["threshold"].value = "40"
    switch(event)


def download(event):
    lines = ["Roll,Student,Python,SQL,DSA,Average,Status"]
    for r in visible:
        name = r[1].replace('"','""')
        if name[0] in "=+-@":
            name = "'" + name
        status = "Pass" if min(r[2:])>=PASS else "Review"
        lines.append(f'{r[0]},"{name}",{r[2]},{r[3]},{r[4]},{sum(r[2:])/3:.1f},{status}')
    link = doc.createElement("a")
    link.href = "data:text/csv;charset=utf-8,"+window.encodeURIComponent("\r\n".join(lines))
    link.download = "results.csv"
    link.click()


keys = ["roll","name","python","sql","dsa"]
for key,event,handler in [
    ("space","change",switch),("search","input",render),("result","change",render),
    ("person","change",profile),("threshold","input",simulate),("action","change",form),
    ("target","change",form),("editor","submit",submit),("restore","click",restore),
    ("export","click",download)]:
    doc[key].bind(event,handler)
render()
form()
doc["controls"].disabled = False
doc["loading"].text = "Ready · Changes stay in this tab until refresh. Use fictional data only."
