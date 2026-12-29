if 'PASS' not in globals():
    from records import PASS, SUBJECTS
def esc(value):
    return str(value).replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")


def summary(rows):
    n = len(rows)
    passed = sum(min(r[2:]) >= PASS for r in rows)
    mean = f"{sum(sum(r[2:]) for r in rows)/(3*n):.1f}%" if n else "—"
    return "".join(f"<article>{key}<strong>{value}</strong></article>"
                   for key,value in zip(["Students","Class average","Passed","Needs review"],[n,mean,passed,n-passed]))


def table(rows):
    if not rows:
        return "<p>No students found. Add a record or adjust the filters.</p>"
    headers = ["Roll","Student",*SUBJECTS,"Average","Status"]
    result = "<table><tr>"+"".join(f"<th>{h}</th>" for h in headers)+"</tr>"
    for r in rows:
        avg = sum(r[2:])/3
        status = "Pass" if min(r[2:]) >= PASS else "Review"
        result += "<tr>"+"".join(f"<td>{esc(x)}</td>" for x in r)
        result += f'<td>{avg:.1f}%</td><td><span class="{status}">{status}</span></td></tr>'
    return result+"</table>"


def bars(values):
    return "".join(f"<p><b>{k} · {v:.1f}%</b><progress value='{v}' max='100'></progress></p>"
                   for k,v in zip(SUBJECTS,values))

