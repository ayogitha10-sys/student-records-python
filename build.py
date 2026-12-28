from pathlib import Path
from html import escape
cdn = "https://cdn.jsdelivr.net/npm/@stlite/browser@1.16.0/build/stlite"
files = "".join(f'<app-file name="{name}" {flag}>\n{escape(Path(name).read_text(encoding="utf-8-sig"))}\n</app-file>' for name,flag in [("app.py","entrypoint"),("records.py","")])
Path("docs").mkdir(exist_ok=True)
Path("docs/index.html").write_text(f"""<!doctype html><html lang="en"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Classroom | Student records by Yogitha</title>
<link rel="stylesheet" href="{cdn}.css">
<script type="module" src="{cdn}.js"></script>
<body><streamlit-app>{files}
<app-file name=".streamlit/config.toml">
[client]
toolbarMode="viewer"
[theme]
primaryColor="#6345D9"
backgroundColor="#FAFAFF"
secondaryBackgroundColor="#EFEEFA"
textColor="#202141"
</app-file>

</streamlit-app></body></html>""",encoding="utf-8")

