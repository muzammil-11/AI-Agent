# =============================
from typing import Dict, Any, List


def decision_node(state: Dict[str, Any]) -> Dict[str, Any]:
    elig = state.get("eligibility", {}).get("status")
    verified = state.get("verification", {}).get("status")

    notes: List[str] = []

    if elig == "eligible" and verified != "needs_review":
        if state.get("interview", {}).get("scheduled"):
            decision = "admit"
            notes.append("Met rules, verified, interview scheduled")
        else:
            # If no interview was scheduled, can choose waitlist or conditional admit
            decision = "waitlist"
            notes.append("Eligible but interview not scheduled; waitlist")
    elif elig == "needs_review":
        decision = "waitlist"
        notes.append("Pending manual review due to verification issues")
    else:
        decision = "reject"
        notes.append("Did not meet eligibility or verification concerns")

    state["decision"] = {"status": decision, "notes": notes}
    state.setdefault("log", []).append(f"Decision: {decision} | Notes: {notes}")
    return state