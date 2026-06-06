from graph.state import SalesState


class QualificationAgent:
    def __init__(self):
        pass

    def qualify(self, lead):
        """Qualify a lead and return qualification details."""
        return {"lead": lead, "qualified": False, "notes": []}


def lead_qualification_agent(state: SalesState) -> SalesState:
    """
    Agent 2: Lead Qualification

    Evaluates research data to determine if prospect is qualified.
    Returns qualification score and reason.
    """

    research_data = state.get("research_data", {})

    company_size = research_data.get("company_size", "")
    funding_stage = research_data.get("funding_stage", "")
    role_seniority = research_data.get("role_seniority", "")

    score = 0

    # Company Size
    if company_size == "50-200 employees":
        score += 33
    elif company_size == "200+ employees":
        score += 33
    elif company_size == "10-50 employees":
        score += 15

    # Funding Stage
    if funding_stage in ["series_b", "series_c", "public"]:
        score += 33
    elif funding_stage == "series_a":
        score += 20
    elif funding_stage in ["seed", "bootstrapped"]:
        score += 10

    # Role Seniority
    if role_seniority in ["c_suite", "vp"]:
        score += 34
    elif role_seniority in ["director", "manager"]:
        score += 20
    elif role_seniority == "ic":
        score += 5

    is_qualified = score >= 30
    print(research_data)
    print(f"Final Score: {score}")

    qualification_reason = (
        f"Lead scored {score}/100 based on company size, "
        f"funding stage, and role seniority."
    )

    return {
        **state,
        "qualification_score": score,
        "qualification_reason": qualification_reason,
        "is_qualified": is_qualified,
        "pipeline_messages": state["pipeline_messages"]
        + [f"Qualification Agent: {state['prospect_name']} scored {score}/100"],
    }
