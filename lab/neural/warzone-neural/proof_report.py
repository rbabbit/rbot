"""Create a read-only HTML evidence snapshot from saved training results."""
import html
import json
from datetime import datetime
from pathlib import Path

root = Path(__file__).resolve().parent
rows = [json.loads(line.lstrip("\ufeff")) for line in
        (root / "research_results.jsonl").read_text(encoding="utf-8").splitlines() if line.strip()]
labels = {1: "Win", 0: "Draw", -1: "Loss"}
wins = sum(r["reward"] == 1 for r in rows)
table = "".join(
    "<tr><td>" + html.escape(Path(r["job"]).name) + "</td><td>" +
    str(r["decisions"]) + "</td><td>" + labels.get(r["reward"], "Unknown") + "</td></tr>"
    for r in rows)
page = f"""<!doctype html><meta charset=utf-8><title>Neural training evidence</title>
<style>body{{background:#17191c;color:#eee;font:16px system-ui;max-width:850px;margin:40px auto;padding:16px}}td,th{{padding:10px;text-align:left;border-bottom:1px solid #444}}strong{{color:#ffbd70}}a{{color:#ffbd70}}</style>
<h1>Warzone neural training evidence</h1>
<p>Snapshot generated {datetime.now():%Y-%m-%d %H:%M:%S}</p>
<p><strong>{wins} wins / {len(rows)} recorded matches</strong></p>
<p>Improvement remains unproven. There is no matched baseline comparison in these records.</p>
<p>The network chooses between two research orderings. The remaining gameplay is controlled by the existing script.</p>
<table><tr><th>Match</th><th>Recorded decisions</th><th>Outcome</th></tr>{table}</table>
<p>Source: research_results.jsonl. Engine logs are in C:/llama/wz-runs.</p>
<a href="http://127.0.0.1:11620/">Open live controller</a>"""
(root / "training-evidence.html").write_text(page, encoding="utf-8")
print(f"Evidence snapshot: {wins}/{len(rows)} wins")
