from pathlib import Path
import html, json

def write_json(report, path):
    Path(path).write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")

def write_html(report, path):
    s = report["summary"]
    rows = "".join("<tr><td>{}</td><td>{}</td><td class='{}'>{}</td><td>{}</td></tr>".format(
        html.escape(x["area"]), html.escape(x["check"]), x["status"],
        x["status"].upper(), html.escape(x["detail"])) for x in report["checks"])
    doc = f'''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width">
<title>OpenSEO Intelligence Report</title><style>
body{{font:15px/1.5 system-ui,sans-serif;margin:32px auto;padding:0 18px;max-width:1100px;color:#172033}}
h1{{color:#24205b}}table{{width:100%;border-collapse:collapse;margin-top:24px}}
th,td{{text-align:left;padding:11px;border-bottom:1px solid #ddd}}.pass{{color:green}}.warning{{color:#946200}}.fail{{color:#b42318}}
</style><body><h1>OpenSEO Intelligence</h1><p>Audit: <a href="{html.escape(report['final_url'], quote=True)}">{html.escape(report['final_url'])}</a></p>
<p>Checks: {s['total']} | Passed: {s['passed']} | Warnings: {s['warnings']} | Failed: {s['failed']}</p>
<table><tr><th>Area</th><th>Check</th><th>Status</th><th>Finding</th></tr>{rows}</table>
<p>Heuristic audit only. Manually validate findings. No ranking or AI-citation guarantees.</p></body></html>'''
    Path(path).write_text(doc, encoding="utf-8")
