from graph.state import SalesState


def report_agent(state: SalesState) -> dict:
    """
    Generate a prospect report from research and qualification data.
    """

    report = f"""
PROSPECT REPORT

Prospect: {state.get('prospect_name')}
Company: {state.get('company')}
Role: {state.get('role')}

Qualification Score:
{state.get('qualification_score')}

Qualification Reason:
{state.get('qualification_reason')}

Research Data:
{state.get('research_data')}
"""

    messages = state.get("pipeline_messages", [])
    messages.append("Prospect report generated.")

    return {
        "report": report,
        "pipeline_messages": messages
    }