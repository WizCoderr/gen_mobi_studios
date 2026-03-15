"""
core/main.py
============

Defines the LangGraph agent pipeline and exposes it through
two public entry-points:

    build_agent() -> CompiledGraph
        Lazily compiles and returns the agent graph.
        Safe to call multiple times (each call builds a fresh graph).
        Used by the Flask background runner.

    run_cli()
        Interactive command-line entry-point (the old __main__ block).
"""

from langchain_core.globals import set_verbose, set_debug
from langgraph.constants import END
from langgraph.graph import StateGraph

from Architect_designer.architect_agent import architect_agent
from builder_agent.builder_agent import builder_agent
from corder.corder_agent import coder_agent
from core import init_project_root, AppState, save_graph_visualization
from planner.planner_agent import planner_agent


# ────────────────────────────────────────────────────────
# Graph factory
# ────────────────────────────────────────────────────────

def build_agent():
    """
    Compile and return a fresh LangGraph agent.

    Called lazily (e.g. once per generation job) so that importing
    this module from Flask does not trigger compilation at startup.
    """

    # Ensure workspace directory exists
    init_project_root()

    # ── Graph ────────────────────────────────────────────
    graph = StateGraph(AppState)

    # ── Nodes ────────────────────────────────────────────
    graph.add_node("planner", planner_agent)
    graph.add_node("architect", architect_agent)
    graph.add_node("coder", coder_agent)
    graph.add_node("builder", builder_agent)

    # ── Edges ────────────────────────────────────────────
    graph.add_edge("planner", "architect")
    graph.add_edge("architect", "coder")

    # ── Coder routing ────────────────────────────────────
    graph.add_conditional_edges(
        "coder",
        lambda s: "builder" if s.get("status") == "DONE" else "coder",
        {
            "builder": "builder",
            "coder": "coder",
        },
    )

    # ── Builder routing ──────────────────────────────────
    graph.add_conditional_edges(
        "builder",
        lambda s: "coder"
        if s.get("build_result") and getattr(s["build_result"], "status", "") == "failed"
        else "END",
        {
            "coder": "coder",
            "END": END,
        },
    )

    # ── Entry point ──────────────────────────────────────
    graph.set_entry_point("planner")

    # ── Compile ──────────────────────────────────────────
    compiled = graph.compile()

    return compiled


# ────────────────────────────────────────────────────────
# CLI runner (backward-compatible)
# ────────────────────────────────────────────────────────

def run_cli():
    """Interactive CLI entry-point (original __main__ behaviour)."""
    set_verbose(True)
    set_debug(True)

    agent = build_agent()
    save_graph_visualization(agent)

    result = agent.invoke(
        {"user_prompt": input("Enter your project description: ")},
        {"recursion_limit": 150},
    )

    print("\nFinal State:")
    print(result)
    print("\nExecution ended. Your app is ready.")


if __name__ == "__main__":
    run_cli()
