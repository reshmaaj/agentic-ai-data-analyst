
from typing import TypedDict, Optional

from langgraph.graph import StateGraph, START, END

from agent.llm_client import generate_sql, generate_insight
from agent.sql_validator import validate_sql
from agent.database import execute_sql

class AnalystState(TypedDict):
    question: str
    conversation_context: str
    sql_query: Optional[str]
    results: Optional[object]
    insight: Optional[str]
    status: str
    error: Optional[str]


def generate_sql_node(state: AnalystState):

    response = generate_sql(
        state["question"],
        state.get("conversation_context", "")
    )

    return {
        "status": response["status"],
        "sql_query": response["content"]
    }


def validate_sql_node(state: AnalystState):

    if state["status"] != "supported":
        return {
            "status": state["status"],
            "error": state["sql_query"]
        }

    is_valid, message = validate_sql(state["sql_query"])

    if is_valid:
        return {
            "status": "valid",
            "error": None
        }

    return {
        "status": "invalid",
        "error": message
    }


def execute_sql_node(state: AnalystState):

    try:
        results = execute_sql(state["sql_query"])

        return {
            "results": results,
            "error": None
        }

    except Exception as error:
        return {
            "status": "execution_error",
            "error": str(error)
        }

def generate_insight_node(state: AnalystState):

    results = state.get("results")

    if results is None or results.empty:
        return {
            "insight": "No records were found for this question."
        }

    insight = generate_insight(
        state["question"],
        state["sql_query"],
        results
    )

    return {
        "insight": insight
    }

def route_after_execution(state: AnalystState):

    if state.get("status") == "execution_error":
        return "end"

    return "insight"


def route_after_validation(state: AnalystState):

    if state["status"] == "valid":
        return "execute"

    return "end"


def build_analyst_graph():

    workflow = StateGraph(AnalystState)

    workflow.add_node("generate_sql", generate_sql_node)
    workflow.add_node("validate_sql", validate_sql_node)
    workflow.add_node("execute_sql", execute_sql_node)
    workflow.add_node("generate_insight", generate_insight_node)

    workflow.add_edge(START, "generate_sql")
    workflow.add_edge("generate_sql", "validate_sql")

    workflow.add_conditional_edges(
        "validate_sql",
        route_after_validation,
        {
            "execute": "execute_sql",
            "end": END
        }
    )

    workflow.add_conditional_edges(
        "execute_sql",
        route_after_execution,
        {
            "insight": "generate_insight",
            "end": END
        }
    )
    workflow.add_edge("generate_insight", END)

    return workflow.compile()


analyst_graph = build_analyst_graph()
