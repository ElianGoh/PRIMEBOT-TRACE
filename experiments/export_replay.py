import json
from pathlib import Path

root = Path(__file__).resolve().parent
rows = [json.loads(line) for line in (root / "results/episodes.jsonl").read_text().splitlines()]
pairs = {(row["index"], row["policy"]): row for row in rows}
changed = next(row for row in rows if row["kind"] == "moved" and row["policy"] == "active-confirm"
               and row["correct_location"] and pairs[row["index"], "active"]["false_location"])
missing = next(row for row in rows if row["kind"] == "missing" and row["policy"] == "active-confirm"
               and row["asked_user"])
examples = [changed, pairs[changed["index"], "active"], missing]
(root / "examples.js").write_text("const examples = " + json.dumps(examples) + ";\n", encoding="utf-8")
