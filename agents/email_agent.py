from graph.state import SalesState


def email_agent(state: SalesState) -> SalesState:

    print(
        f"\n[Email Agent] Generating email for "
        f"{state['prospect_name']}..."
    )

    research_data = state.get("research_data", {})

    email_body = f"""
Hi {state['prospect_name']},

I noticed that {state['company']} operates in the {research_data.get('industry')} space.

Given your role as {state['role']}, I thought it would be valuable to connect and explore potential opportunities to help your team.

Would you be open to a brief conversation next week?

Best regards,
Gaurav
"""

    return {
        **state,
        "email_body": email_body,
        "pipeline_messages": (
            state["pipeline_messages"]
            + [
                f"Email Agent: Generated outreach email for "
                f"{state['prospect_name']}"
            ]
        )
    }