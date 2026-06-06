import json
from functools import lru_cache

from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import (
    SystemMessage,
    HumanMessage
)

from graph.state import SalesState
from utils.crm_mock import write_to_crm


@lru_cache(maxsize=1)
def get_llm() -> ChatGroq:
    load_dotenv()
    return ChatGroq(
        model="llama-3.3-70b-versatile",
        temperature=0.3
    )


def crm_update_agent(state: SalesState) -> SalesState:
    """
    Agent 3: CRM Update

    Formats qualified prospect data into a structured CRM record.
    Also generates a personalized first-touch email draft.

    Only runs when is_qualified is True.
    """

    print(
        f"\n[CRM Agent] Creating CRM record "
        f"for {state['prospect_name']}..."
    )

    system_prompt = """
    You are a CRM specialist.

    Given prospect research and qualification data,
    you create a clean, structured CRM record and a
    personalized first-touch email.

    Return ONLY valid JSON with this structure:

    {
        "contact": {
            "name": "<full name>",
            "email": "<email>",
            "company": "<company>",
            "role": "<role>",
            "linkedin_url": "<url or null>"
        },
        "lead_details": {
            "industry": "<industry>",
            "company_size": "<size>",
            "funding_stage": "<stage>",
            "qualification_score": <score>,
            "qualification_reason": "<reason>",
            "pain_points": ["<pain1>", "<pain2>"],
            "tech_stack": ["<tool1>", "<tool2>"]
        },
        "outreach": {
            "first_touch_email_subject": "<subject line>",
            "first_touch_email_body":
                "<personalized email body, 4-5 sentences>",
            "personalization_notes":
                "<what makes this prospect unique>"
        },
        "next_steps": "<recommended next action>"
    }
    """

    user_message = f"""
    Create a CRM record for this qualified lead:

    Name: {state['prospect_name']}
    Company: {state['company']}
    Role: {state['role']}
    Email: {state['email']}
    LinkedIn: {state.get('linkedin_url', 'N/A')}

    Qualification Score:
    {state['qualification_score']}/100

    Qualification Reason:
    {state['qualification_reason']}

    Research Data:

    {json.dumps(state.get('research_data', {}), indent=2)}

    Generate a structured CRM record with a
    personalized outreach email.
    """

    try:

        response = get_llm().invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_message)
        ])

        raw_content = response.content.strip()

        if raw_content.startswith("```"):
            raw_content = raw_content.split("```")[1]

            if raw_content.startswith("json"):
                raw_content = raw_content[4:]

        crm_data = json.loads(raw_content)

        # Write to CRM
        crm_record = write_to_crm(crm_data)

        print(
            f"[CRM Agent] Record created successfully. "
            f"ID: {crm_record.get('id')}"
        )

        return {
            **state,
            "crm_record": crm_record,
            "crm_updated": True,
            "pipeline_messages": (
                state["pipeline_messages"] + [
                    f"CRM Agent: Successfully created "
                    f"CRM record {crm_record.get('id')} "
                    f"for {state['prospect_name']}. "
                    f"First-touch email draft generated."
                ]
            )
        }

    except (json.JSONDecodeError, Exception) as e:

        print(f"[CRM Agent] Error: {e}")

        return {
            **state,
            "crm_record": None,
            "crm_updated": False,
            "pipeline_messages": (
                state["pipeline_messages"] + [
                    f"CRM Agent: Failed to create CRM "
                    f"record. Error: {str(e)}"
                ]
            )
        }
