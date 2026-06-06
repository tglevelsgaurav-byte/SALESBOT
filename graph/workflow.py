from langgraph.graph import StateGraph, END
from graph.state import SalesState
from agents.research_agent import prospect_research_agent
from agents.qualification_agent import lead_qualification_agent
from agents.crm_agent import crm_update_agent
from agents.report_agent import report_agent
from agents.approval_agent import approval_agent
from agents.email_agent import email_agent


def route_after_research(state: SalesState) -> str:
    """
    Route to qualification if research succeeded.
    Exit early if research failed.
    """

    if state.get("research_data"):
        return "qualify"

    print("[Router] Research failed. Exiting pipeline.")
    return END


def route_after_qualification(state: SalesState) -> str:
    """
    Route to CRM update only if lead is qualified.
    Exit if lead is disqualified.
    """

    if state.get("is_qualified"):
        return "report"

    print(
        f"[Router] Lead disqualified "
        f"(score: {state.get('qualification_score')}). "
        f"Skipping CRM update."
    )

    return END


def route_after_approval(state):

    if state.get("approved"):
        return "update_crm"

    return END


def build_sales_workflow() -> StateGraph:
    """
    Build and compile the multi-agent sales workflow graph.
    """

    workflow = StateGraph(SalesState)

    # Register agent nodes
    workflow.add_node("research", prospect_research_agent)

    workflow.add_node("qualify", lead_qualification_agent)

    workflow.add_node("update_crm", crm_update_agent)

    workflow.add_node("report", report_agent)

    workflow.add_node("approval", approval_agent)

    workflow.add_node("email", email_agent)

    # Set entry point
    workflow.set_entry_point("research")

    # Add conditional edges
    workflow.add_conditional_edges(
        "research", route_after_research, {"qualify": "qualify", END: END}
    )

    workflow.add_conditional_edges(
        "qualify", route_after_qualification, {"report": "report", END: END}
    )

    workflow.add_edge("report", "approval")

    workflow.add_conditional_edges(
        "approval", route_after_approval, {"update_crm": "update_crm", END: END}
    )

    # Final edge
    workflow.add_edge("update_crm", "email")
    workflow.add_edge("email", END)
    return workflow.compile()


# Export compiled graph
sales_pipeline = build_sales_workflow()
