from typing import Dict, Any
from utils.rules import PROGRAM_RULES, check_rules


def eligibility_node(state: Dict[str, Any]) -> Dict[str, Any]:
    app = state.get("applicant", {})

    program = app.get("program", "GENERAL")
    rules = PROGRAM_RULES.get(program, PROGRAM_RULES["GENERAL"])

    passed, reasons = check_rules(app, rules)

    if state.get("verification", {}).get("status") == "needs_review":
        status = "needs_review"
    else:
        status = "eligible" if passed else "not_eligible"

    state["eligibility"] = {"status": status, "reasons": reasons}
    state.setdefault("log", []).append(f"Eligibility: {status} | Reasons: {reasons}")
    return state