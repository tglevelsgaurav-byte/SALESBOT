from typing import (
    TypedDict,
    Optional,
    List,
    Dict,
    Any
)


class SalesState(TypedDict):
    """
    Shared state across all agents
    in the sales workflow.

    Every agent reads this in full
    and returns an updated version.
    """

    # --- Input fields ---
    # Set at pipeline start
    prospect_name: str
    company: str
    role: str
    email: str
    linkedin_url: Optional[str]

    # --- Research Agent outputs ---
    research_data: Optional[
        Dict[str, Any]
    ]

    # --- Qualification Agent outputs ---
    qualification_score: Optional[int]
    qualification_reason: Optional[str]
    is_qualified: Optional[bool]

    # --- CRM Agent outputs ---
    crm_record: Optional[
        Dict[str, Any]
    ]

    crm_updated: Optional[bool]
    report: Optional[str]
    approved: Optional[bool]
    
    email_body: str | None

    # --- Observability ---
    pipeline_messages: List[str]    
