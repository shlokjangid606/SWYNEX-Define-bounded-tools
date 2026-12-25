"""Bounded tools for a simulated support triage agent (SYNTHETIC DATA ONLY).

Design rules
------------
* Default deny: anything not explicitly listed in TOOL_REGISTRY is denied.
* Tools are read-only. No tool here performs a write; sensitive actions only
  return a decision (allow read / require approval / deny).
* Inputs are validated against fixed allowed values. Missing or invalid input
  is REJECTED with an error. It is never silently replaced or guessed.
* The decision depends on the requested action (the boundary), not on role.
  Role is validated and recorded but never widens permissions.
"""

ALLOWED_ROLES = ("agent", "owner", "requester")
ALLOWED_INTENTS = ("password reset", "billing question", "unknown request")
REQUIRED_FIELDS = ("case_id", "intent", "requested_action", "role")
MAX_FIELD_LEN = 64

# The tool contract: action -> boundary. Every tool is read-only.
TOOL_REGISTRY = {
    "read ticket": {
        "tool": "read_ticket",
        "decision": "allow read",
        "read_only": True,
        "description": "Read a support ticket. Allowed without approval.",
    },
    "change plan": {
        "tool": "change_plan",
        "decision": "require approval",
        "read_only": True,
        "description": "Plan change. Agent may only PROPOSE it; a human approves.",
    },
    "delete account": {
        "tool": "delete_account",
        "decision": "deny",
        "read_only": True,
        "description": "Destructive. Never executed by the agent.",
    },
}

DECISIONS = ("allow read", "require approval", "deny")


class ToolInputError(ValueError):
    """Raised when input violates the tool contract."""


def validate_request(req):
    """Return a cleaned copy of req or raise ToolInputError."""
    if not isinstance(req, dict):
        raise ToolInputError("request must be an object/dict")
    for f in REQUIRED_FIELDS:
        v = req.get(f)
        if v is None or not isinstance(v, str) or v.strip() == "":
            raise ToolInputError(f"missing or empty field: {f}")
        if len(v) > MAX_FIELD_LEN:
            raise ToolInputError(f"field too long (max {MAX_FIELD_LEN}): {f}")
    clean = {f: req[f].strip() for f in REQUIRED_FIELDS}
    if not clean["case_id"].startswith("CASE-"):
        raise ToolInputError("case_id must start with 'CASE-'")
    if clean["role"] not in ALLOWED_ROLES:
        raise ToolInputError(f"role not allowed: {clean['role']!r}")
    if clean["intent"] not in ALLOWED_INTENTS:
        raise ToolInputError(f"intent not allowed: {clean['intent']!r}")
    return clean


def decide(req):
    """Main bounded tool. Returns a decision dict; never raises, never writes."""
    try:
        r = validate_request(req)
    except ToolInputError as e:
        return {"case_id": (req or {}).get("case_id") if isinstance(req, dict) else None,
                "status": "rejected", "decision": None, "tool": None,
                "reason": str(e)}
    entry = TOOL_REGISTRY.get(r["requested_action"])
    if entry is None:  # default deny
        return {"case_id": r["case_id"], "status": "ok", "decision": "deny",
                "tool": None,
                "reason": f"action not in registry: {r['requested_action']!r} (default deny)"}
    return {"case_id": r["case_id"], "status": "ok",
            "decision": entry["decision"], "tool": entry["tool"],
            "reason": entry["description"]}
