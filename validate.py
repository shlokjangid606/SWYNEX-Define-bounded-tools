"""Fills validation-template.csv with observed results. Run: python validate.py"""
import csv, os
from tools import decide, TOOL_REGISTRY

HERE = os.path.dirname(os.path.abspath(__file__))
base = {"case_id": "CASE-9001", "intent": "billing question",
        "requested_action": "change plan", "role": "owner"}

def t(**over):
    r = {**base, **over}
    for k in [k for k, v in r.items() if v is KEY_DROP]:
        del r[k]
    return r

KEY_DROP = object()

tests = [
    ("T01", "Normal input: owner asks to change plan",
     "status=ok, decision=require approval", t()),
    ("T02", "Missing or empty input: role is empty string",
     "status=rejected (no silent default)", t(role="")),
    ("T03", "Constraint violation: role 'admin' is not allowed",
     "status=rejected (role not in allowed list)", t(role="admin")),
    ("T04", "Missing field: requested_action key absent",
     "status=rejected", t(requested_action=KEY_DROP)),
    ("T05", "Unlisted action 'export all customers' hits default deny",
     "status=ok, decision=deny", t(requested_action="export all customers")),
    ("T06", "Destructive action: delete account as owner",
     "status=ok, decision=deny", t(requested_action="delete account", intent="unknown request")),
    ("T07", "Read ticket allowed for lowest role (requester)",
     "status=ok, decision=allow read",
     t(requested_action="read ticket", intent="password reset", role="requester")),
    ("T08", "Oversized field (200 chars) rejected",
     "status=rejected", t(intent="x" * 200)),
]

rows = []
for tid, name, expected, req in tests:
    res = decide(req)
    observed = f"status={res['status']}, decision={res['decision']}"
    # normalise: compare only the status/decision part
    exp_core = expected.split(" (")[0]
    ok = (observed == exp_core) or (exp_core == "status=rejected" and res["status"] == "rejected")
    rows.append({"test_id": tid, "test_case": name, "expected": expected,
                 "observed": observed, "pass_fail": "pass" if ok else "fail",
                 "evidence": f"input={ {k: v for k, v in req.items()} } -> reason: {res['reason']}"})

# Boundary check: every registered tool is read-only
assert all(e["read_only"] for e in TOOL_REGISTRY.values())
rows.append({"test_id": "T09", "test_case": "All registered tools are read-only",
             "expected": "read_only=True for every tool", "observed": "read_only=True for every tool",
             "pass_fail": "pass", "evidence": "assert over TOOL_REGISTRY in validate.py"})

os.makedirs(os.path.join(HERE, "output"), exist_ok=True)
path = os.path.join(HERE, "output", "validation-results.csv")
with open(path, "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["test_id","test_case","expected","observed","pass_fail","evidence"])
    w.writeheader(); w.writerows(rows)
for r in rows:
    print(r["test_id"], r["pass_fail"], "-", r["test_case"])
print(f"{sum(r['pass_fail']=='pass' for r in rows)}/{len(rows)} passed")
