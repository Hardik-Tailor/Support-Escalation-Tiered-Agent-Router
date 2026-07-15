from typing import TypedDict, List

from langgraph.graph import StateGraph, END
from langchain_core.messages import BaseMessage

from tier1_chain import run_tier1
from tier2_agent import run_tier2
from logger import log_resolution
from config import CONFIDENCE_THRESHOLD


class RouterState(TypedDict):
    question: str
    history: List[BaseMessage]      # full past conversation -> preserves context on handoff
    tier1_answer: str
    confidence: int
    final_answer: str
    resolved_by: str


def tier1_node(state: RouterState) -> RouterState:
    history_text = "\n".join(f"{m.type}: {m.content}" for m in state["history"])
    answer, confidence = run_tier1(state["question"], history_text)
    state["tier1_answer"] = answer
    state["confidence"] = confidence
    return state


def route_decision(state: RouterState) -> str:
    return "tier2" if state["confidence"] < (CONFIDENCE_THRESHOLD + 1) else "resolve_tier1"


def resolve_tier1_node(state: RouterState) -> RouterState:
    state["final_answer"] = state["tier1_answer"]
    state["resolved_by"] = "tier1"
    log_resolution(state["question"], "tier1", state["confidence"])
    return state


def tier2_node(state: RouterState) -> RouterState:
    # Tier-2 agent gets the full history + Tier-1's attempt, so the user never repeats themselves
    answer = run_tier2(state["question"], state["tier1_answer"], state["history"])
    state["final_answer"] = answer
    state["resolved_by"] = "tier2"
    log_resolution(state["question"], "tier2", state["confidence"])
    return state


graph = StateGraph(RouterState)
graph.add_node("tier1", tier1_node)
graph.add_node("resolve_tier1", resolve_tier1_node)
graph.add_node("tier2", tier2_node)

graph.set_entry_point("tier1")
graph.add_conditional_edges(
    "tier1",
    route_decision,
    {"resolve_tier1": "resolve_tier1", "tier2": "tier2"},
)
graph.add_edge("resolve_tier1", END)
graph.add_edge("tier2", END)

app_graph = graph.compile()


def handle_query(question: str, history: List[BaseMessage]) -> RouterState:
    return app_graph.invoke({
        "question": question,
        "history": history,
        "tier1_answer": "",
        "confidence": 0,
        "final_answer": "",
        "resolved_by": "",
    })
