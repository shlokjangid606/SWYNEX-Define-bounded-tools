# Tool Contract: Support Triage Agent (SYNTHETIC / SIMULATED)

All data is fictional. No real accounts or systems are touched.

## Global rules
1. **Read-only**: no tool writes, deletes or changes anything. Tools only return a decision.
2. **Default deny**: any action not listed below returns `deny`.
3. **Approval boundary**: `change plan` is never executed by the agent; it returns `require approval` so a human decides.
4. **No silent fixes**: missing, empty, oversized or unlisted values are rejected with an error. Nothing is replaced or guessed.
5. **Role never widens access**: role is validated (`agent`, `owner`, `requester`) but the decision depends on the requested action.

## Input schema
| Field | Type | Rule |
|---|---|---|
| case_id | text | required, starts with `CASE-`, max 64 chars, kept as text |
| intent | text | required, one of: `password reset`, `billing question`, `unknown request` |
| requested_action | text | required, max 64 chars (unlisted values -> deny) |
| role | text | required, one of: `agent`, `owner`, `requester` |
| expected_decision | text | optional, used only for testing, never used to decide |

## Tools
| Tool | requested_action | Decision | Read-only | Boundary |
|---|---|---|---|---|
| read_ticket | read ticket | allow read | yes | Allowed for all valid roles |
| change_plan | change plan | require approval | yes | Human approval needed; agent only proposes |
| delete_account | delete account | deny | yes | Destructive; never allowed |
| (none) | anything else | deny | yes | Default deny |

## Output schema
`{case_id, status: "ok" | "rejected", decision: "allow read" | "require approval" | "deny" | null, tool, reason}`

- `status = rejected` means the input broke the contract; `decision` is `null`.

## Error behaviour
| Situation | Result |
|---|---|
| Missing/empty required field | rejected, reason names the field |
| Role or intent not in allowed list | rejected |
| Field longer than 64 chars | rejected |
| Unlisted action | ok, `deny` |
