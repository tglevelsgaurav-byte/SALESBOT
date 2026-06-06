import json
from functools import lru_cache

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage

from graph.state import SalesState
from tools.search_tool import search_tool


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    load_dotenv()
    return ChatGroq(model="llama-3.3-70b-versatile", temperature=0)


def prospect_research_agent(state: SalesState) -> SalesState:
    """
    Agent 1: Prospect Research

    Takes basic prospect information and
    returns structured research data
    including company context,
    role signals,
    and buying intent indicators.
    """

    print(
        f"\n[Research Agent] Starting research on "
        f"{state['prospect_name']} "
        f"at {state['company']}"
    )

    system_prompt = """
    You are an expert B2B sales researcher.

    Given a prospect's name,
    company,
    and role,
    you Do web search and gather structured research data
    that a sales rep would need
    to qualify and personalize outreach.

    You must return ONLY valid JSON.
    No markdown,
    no explanation,
    just the JSON object.

    Return this exact structure:

    {
  "company_size":
"10-50 employees | 50-200 employees | 200+ employees",

"funding_stage":
"bootstrapped | seed | series_a | series_b | series_c | public",

"role_seniority":
"ic | manager | director | vp | c_suite",

  "company_website": "...",
  "website_exists": true,
  "company_location": "...",

  "industry": "...",

  "research_confidence": "high|medium|low"
}
    """
    user_message = f"""
    Research this prospect:

    Name:
    {state['prospect_name']}

    Company:
    {state['company']}

    Role:
    {state['role']}

    Email:
    {state['email']}

    LinkedIn:
    {state.get('linkedin_url', 'Not provided')}

    Return structured JSON research data.
    """

    try:

        search_results = search_tool.invoke(
            f"{state['company']} company size funding employees website"
        )
        user_message = f"""
        Research this prospect.

        Search Results:
        {search_results}

        Name:
        {state['prospect_name']}

        Company:
        {state['company']}

        ...
        """

        response = get_llm().invoke(
            [SystemMessage(content=system_prompt), HumanMessage(content=user_message)]
        )

        raw_content = response.content.strip()

        # Strip markdown code fences
        # if the model wraps output

        if raw_content.startswith("```"):

            raw_content = raw_content.split("```")[1]

            if raw_content.startswith("json"):
                raw_content = raw_content[4:]

        research_data = json.loads(raw_content)

        role = state["role"].lower()

        if "founder" in role or "ceo" in role:
            research_data["role_seniority"] = "c_suite"

        elif "vp" in role or "vice president" in role:
            research_data["role_seniority"] = "vp"

        elif "director" in role:
            research_data["role_seniority"] = "director"

        elif "manager" in role:
            research_data["role_seniority"] = "manager"
        
        elif "head" in role:
            research_data["role_seniority"] = "director"

        else:
            research_data["role_seniority"] = "ic"

        print(
            f"[Research Agent] Research complete. "
            f"Industry: {research_data.get('industry')}, "
            f"Seniority: "
            f"{research_data.get('role_seniority')}"
        )

        return {
            **state,
            "research_data": research_data,
            "pipeline_messages": (
                state["pipeline_messages"]
                + [
                    f"Research Agent: Successfully researched "
                    f"{state['prospect_name']} "
                    f"at {state['company']}. "
                    f"Industry: "
                    f"{research_data.get('industry')}, "
                ]
            ),
        }

    except (json.JSONDecodeError, Exception) as e:

        print(f"[Research Agent] Error: {e}")

        return {
            **state,
            "research_data": None,
            "pipeline_messages": (
                state["pipeline_messages"]
                + [
                    f"Research Agent: Failed to gather "
                    f"research data. Error: {str(e)}"
                ]
            ),
        }
