from pathlib import Path
from records import SAMPLE, SUBJECTS, PASS
from display import summary, table

code = f"{SAMPLE=}\n{SUBJECTS=}\n{PASS=}\n" + "\n".join(Path(f).read_text(encoding="utf-8-sig") for f in ["display.py","browser_app.py"])
page = """<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Classroom | Student records by Yogitha</title><link rel="icon" href="data:,">
<style>
*{box-sizing:border-box}body{background:#f6f6ff;color:#222345;font:15px/1.5 system-ui;margin:auto;max-width:1220px;padding:4% 3%}
header,.line,nav{display:flex;align-items:center;justify-content:space-between;gap:10px;flex-wrap:wrap}
h1,h2,h3,p{margin:6px 0 14px}h1{letter-spacing:-1px;font-size:32px}b,a,summary{color:#563ac6}small,#loading{color:#555a78}
fieldset{padding:0;margin:0;border:0;min-width:0}#stats,main,.marks{display:grid;grid-template-columns:repeat(4,1fr);gap:16px;margin:20px 0}
article,section,aside{background:white;padding:20px;border-radius:18px;border:1px solid #e1e1f2;box-shadow:0 4px 12px #33228806;min-width:0}
article:first-child,#submit{background:#593dd1;color:white}article:nth-child(3){color:#007562}article:last-child{color:#9a4c16}strong{display:block;font-size:30px}
main{grid-template-columns:2.25fr 1fr}input,select,button{max-width:100%;padding:10px;border-radius:9px;border:1px solid #d8d9ed;background:white;color:inherit;font:inherit}
button,summary,select{cursor:pointer;font-weight:600}button:hover,summary:hover{background:#ebe6ff}button{color:#5234ca}aside input,aside select,#submit{width:100%;margin:6px 0 12px}
.marks{grid-template-columns:repeat(3,1fr);gap:8px;margin:0}
table{border-collapse:collapse;width:100%;text-align:left;font-size:14px}td,th{padding:12px 7px;border-bottom:1px solid #ededf7}th{background:#f4f3ff}
.Pass,.Review{padding:4px 9px;border-radius:20px;background:#ddf8ef;color:#08634d}.Review{background:#fff0d9;color:#914b0e}
#register{overflow:auto;margin:16px 0}details{margin-top:12px;border-top:1px solid #e5e4f4;padding-top:12px}
summary{padding:6px}progress,input[type=range]{width:100%;accent-color:#6345d9}#notice{color:#542bbb}footer{margin:18px 0}
@media(max-width:950px){main{grid-template-columns:1fr}#stats{grid-template-columns:1fr 1fr;gap:8px}section,article{padding:12px}strong{font-size:24px}}
</style>
<script defer src="./brython.js"></script>
<body onload="brython()">
<header><div><b>CLASSROOM &nbsp; / &nbsp; LEARNING ANALYTICS</b><h1>Class overview</h1></div><a href="https://github.com/ayogitha10-sys/student-records-python">Python source &amp; tests ↗</a></header>
<div id="loading" role="status">Loading Python controls… If blocked, open this link in your regular browser.</div>
<div id="stats">STATS</div>
<fieldset id="controls" disabled>
<nav><select id="space" aria-label="Workspace"><option>Sample class</option><option>My class</option></select><small>Review flags any mark below 40. Filters only affect the register and CSV.</small><button id="restore">Restore sample class</button></nav>
<main><section><h2>Class register</h2><div class="line"><input type="search" id="search" placeholder="Name or roll number" aria-label="Search"><select id="result" aria-label="Result"><option>All students</option><option>Pass</option><option>Review</option></select><button id="export">Download results ↓</button></div>
<div id="register">TABLE</div>
<details><summary>Student profile</summary><select id="person" aria-label="Choose a student"></select><div id="detail"></div></details>
<details><summary>Subject analysis</summary><p>Class average by subject</p><div id="analysis"></div></details>
<details><summary>What if?</summary><label>Minimum per subject<input type="range" id="threshold" value="40"></label><div id="projection"></div><small>Simulation only. The register stays unchanged.</small></details>
</section><aside><h2>Manage records</h2><select id="action" aria-label="Action"><option>Add</option><option>Edit</option><option>Delete</option></select><select hidden id="target" aria-label="Select record"></select>
<form id="editor"><div id="fields"><label>Roll number<input id="roll" required type="number" min="1" max="999999"></label><label>Student name<input id="name" required maxlength="60"></label><div class="marks">MARKS</div></div>
<button id="submit">Save student</button><p id="notice" role="status"></p></form>
<small>Try it · Open Student profile for Kabir. Edit roll 102 and change DSA from 35 to 40. Watch the pass count change.</small></aside></main></fieldset>
<footer>Built by Yogitha · Python in your browser · Export before leaving</footer>
<script type="text/python">
CODE
</script></body></html>"""
marks = "".join(f'<label>{s}<input id="{s.lower()}" required type="number" min="0" max="100" value="0"></label>' for s in SUBJECTS)
Path("docs/index.html").write_text(page.replace("STATS",summary(SAMPLE)).replace("TABLE",table(SAMPLE)).replace("MARKS",marks).replace("CODE",code),encoding="utf8")
