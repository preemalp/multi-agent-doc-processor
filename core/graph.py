from typing import TypedDict, Optional
from langgraph.graph import StateGraph, END

from agents.summarizer import summarize
from agents.extractor import extract
from agents.qa_agent import answer_questions
from agents.aggregator import aggregate


# ── State ──────────────────────────────────────────────────────────────────────

class DocState(TypedDict):
    filename: str
    text: str
    summary: Optional[str]
    extracted: Optional[dict]
    qa: Optional[dict]
    final_output: Optional[dict]
    error: Optional[str]


# ── Nodes ──────────────────────────────────────────────────────────────────────

def summarizer_node(state: DocState) -> DocState:
    try:
        state["summary"] = summarize(state["text"])
    except Exception as e:
        state["error"] = f"Summarizer failed: {e}"
    return state


def extractor_node(state: DocState) -> DocState:
    try:
        state["extracted"] = extract(state["text"])
    except Exception as e:
        state["error"] = f"Extractor failed: {e}"
        state["extracted"] = {}
    return state


def qa_node(state: DocState) -> DocState:
    try:
        state["qa"] = answer_questions(state["text"])
    except Exception as e:
        state["error"] = f"Q&A agent failed: {e}"
        state["qa"] = {}
    return state


def aggregator_node(state: DocState) -> DocState:
    state["final_output"] = aggregate(
        summary=state.get("summary", ""),
        extracted=state.get("extracted", {}),
        qa=state.get("qa", {}),
    )
    return state


# ── Graph ──────────────────────────────────────────────────────────────────────

def build_graph():
    graph = StateGraph(DocState)

    graph.add_node("summarizer", summarizer_node)
    graph.add_node("extractor",  extractor_node)
    graph.add_node("qa",         qa_node)
    graph.add_node("aggregator", aggregator_node)

    graph.set_entry_point("summarizer")
    graph.add_edge("summarizer", "extractor")
    graph.add_edge("extractor",  "qa")
    graph.add_edge("qa",         "aggregator")
    graph.add_edge("aggregator", END)

    return graph.compile()
