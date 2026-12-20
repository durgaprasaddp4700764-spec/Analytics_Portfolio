"""Regenerate both case studies and embed the checked results in a standalone HTML file."""
import json
from pathlib import Path
from leave.analyze import analyze as leave_analysis
from payments.analyze import analyze as payment_analysis

root = Path(__file__).resolve().parent
data = {"pay": payment_analysis(), "hr": leave_analysis()}
template = (root / 'dashboard.template').read_text(encoding='utf-8')
for key, frame in data.items():
    records = json.loads(frame.to_json(orient='records'))
    safe_json = json.dumps(records, ensure_ascii=True).replace('<', r'\u003c')
    template = template.replace('@@' + key + '@@', safe_json)
(root / "Dashboard.html").write_text(template, encoding='utf-8')
print("Open Dashboard.html to explore the results.")
