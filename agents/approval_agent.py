from graph.state import SalesState


def approval_agent(state: SalesState) -> dict:
    """
    Mock approval step.
    """

    print("\n===== REPORT READY =====\n")
    print(state.get("report"))

    messages = state.get("pipeline_messages", [])
    messages.append("Report approved.")

    return {
        "approved": True,
        "pipeline_messages": messages
    }