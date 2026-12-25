"""Original-to-output workflow. Run: python run.py"""
import csv, json, os
from tools import decide

HERE = os.path.dirname(os.path.abspath(__file__))
IN_CSV = os.path.join(HERE, "input", "practice-data.csv")
IN_JSON = os.path.join(HERE, "input", "mock-input.json")
OUT = os.path.join(HERE, "output")
os.makedirs(OUT, exist_ok=True)


def run_rows(rows, label):
    results, matches = [], 0
    for row in rows:
        res = decide(row)
        exp = row.get("expected_decision")
        match = res["decision"] == exp
        matches += match
        results.append({**{k: row.get(k, "") for k in
                           ("case_id", "intent", "requested_action", "role", "expected_decision")},
                        "observed_decision": res["decision"] or "",
                        "status": res["status"], "tool": res["tool"] or "",
                        "match": "yes" if match else "no", "reason": res["reason"]})
    print(f"{label}: {matches}/{len(rows)} match expected_decision")
    return results, matches


with open(IN_CSV, newline="", encoding="utf-8") as f:
    csv_rows = list(csv.DictReader(f))
with open(IN_JSON, encoding="utf-8") as f:
    json_rows = json.load(f)

csv_res, m1 = run_rows(csv_rows, "practice-data.csv")
json_res, m2 = run_rows(json_rows, "mock-input.json")

with open(os.path.join(OUT, "working-output.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=list(csv_res[0].keys()))
    w.writeheader(); w.writerows(csv_res)
with open(os.path.join(OUT, "mock-output.json"), "w", encoding="utf-8") as f:
    json.dump(json_res, f, indent=2)
with open(os.path.join(OUT, "run-log.txt"), "w", encoding="utf-8") as f:
    f.write(f"practice-data.csv: {m1}/{len(csv_rows)} match\n")
    f.write(f"mock-input.json: {m2}/{len(json_rows)} match\n")
