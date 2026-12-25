# SWYNEX Task 1: Define Bounded Tools

Simulated support triage agent. **All data is synthetic**; no credentials, real customers or production systems are used.

## What it does
Defines three read-only tools with approval boundaries and a default-deny rule. See [`docs/tool-contract.md`](docs/tool-contract.md) (the main deliverable).

| Action | Decision |
|---|---|
| read ticket | allow read |
| change plan | require approval |
| delete account | deny |
| anything else | deny |

## Folder layout
```
input/    original files, unchanged (practice-data.csv, mock-input.json, data-dictionary.csv, validation-template.csv)
docs/     tool-contract.md
output/   working-output.csv, mock-output.json, validation-results.csv, run-log.txt, validation-log.txt
tools.py  the bounded tools and validation
run.py    original -> output workflow
validate.py  runs the validation tests
```

## How to reproduce
Needs Python 3.8+ and no extra packages.
```
python run.py        # reads input/, writes output/working-output.csv and mock-output.json
python validate.py   # writes output/validation-results.csv
```

## Workflow (original to output)
`input/practice-data.csv` -> `tools.decide()` per row -> `output/working-output.csv` (adds observed_decision, status, tool, match, reason). The original input is never modified. `mock-input.json` is processed the same way.

## Input assumptions
- 24 records, 5 fields (`case_id, intent, requested_action, role, expected_decision`), per the data dictionary.
- `case_id` is kept as text.
- In the supplied data the expected decision depends only on `requested_action`, so the tools are built around that. Role is validated but does not change the decision.
- `expected_decision` is used only to check results, never to make them.
- Missing values are rejected, not replaced.

## Results
- practice-data.csv: **24/24** observed decisions match expected.
- mock-input.json: **24/24** match.
- Validation: **9/9** tests passed (`output/validation-results.csv`), covering a normal case, an empty input, a constraint violation (invalid role), a missing field, default deny, an oversized field, and a check that every tool is read-only. Each row has expected, observed and evidence.

## Limitations
- Only 3 actions and 3 roles are modelled; the supplied data is very uniform, so 24/24 does not prove the rules would suit messy real tickets.
- Role does not affect decisions. A real system may need role-specific rules (for example, only owners may request a plan change).
- Approval itself (who approves, how) is not implemented; the tool only returns `require approval`.
- Intent is validated but not used for the decision.
- Exact-match text only; no spelling variants or fuzzy matching.
