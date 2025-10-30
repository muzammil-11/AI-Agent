# =============================
from typing import TypedDict, List, Optional, Dict, Any
from langgraph.graph import StateGraph, END

from agents.intake_agent import intake_node
from agents.verification_agent import verification_node
from agents.eligibility_agent import eligibility_node
from agents.scheduler_agent import scheduler_node
from agents.decision_agent import decision_node
from agents.offer_agent import offer_node


class Applicant(TypedDict, total=False):
    applicant_id: str
    name: str
    email: str
    program: str
    gpa: float
    ielts: float
    extras: Dict[str, Any]


class AdmissionState(TypedDict, total=False):
    applicant: Applicant
    documents: Dict[str, Any]
    verification: Dict[str, Any]
    eligibility: Dict[str, Any]
    interview: Dict[str, Any]
    decision: Dict[str, Any]
    offer: Dict[str, Any]
    log: List[str]


def build_graph():
    graph = StateGraph(AdmissionState)

    # Nodes
    graph.add_node("intake", intake_node)
    graph.add_node("verify", verification_node)
    graph.add_node("eligibility", eligibility_node)
    graph.add_node("schedule", scheduler_node)
    graph.add_node("decision", decision_node)
    graph.add_node("offer", offer_node)

    # Edges (phases)
    graph.set_entry_point("intake")
    graph.add_edge("intake", "verify")
    graph.add_edge("verify", "eligibility")

    def route_after_eligibility(state: AdmissionState):
        status = state.get("eligibility", {}).get("status")
        if status == "eligible":
            return "schedule"
        elif status == "needs_review":
            return "decision"  # allow manual/auto decision based on review
        else:
            return "decision"  # not_eligible -> straight to decision

    graph.add_conditional_edges("eligibility", route_after_eligibility, {"schedule": "schedule", "decision": "decision"})

    graph.add_edge("schedule", "decision")
    graph.add_edge("decision", "offer")
    graph.add_edge("offer", END)

    return graph.compile()