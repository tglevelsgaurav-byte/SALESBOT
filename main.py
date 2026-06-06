from dotenv import load_dotenv


load_dotenv()

from graph.workflow import sales_pipeline


def run_sales_pipeline(prospect: dict) -> dict:
    """
    Run the full sales AI workflow for a single prospect.

    Args:
        prospect: Dict with keys:
            prospect_name,
            company,
            role,
            email,
            linkedin_url (optional)

    Returns:
        Final pipeline state with all agent outputs.
    """

    initial_state = {
        "prospect_name": prospect["prospect_name"],
        "company": prospect["company"],
        "role": prospect["role"],
        "email": prospect["email"],
        "linkedin_url": prospect.get("linkedin_url"),
        "research_data": None,
        "qualification_score": None,
        "qualification_reason": None,
        "is_qualified": None,
        "crm_record": None,
        "crm_updated": None,
        "pipeline_messages": []
    }

    print(f"\n{'=' * 60}")
    print(
        f"RUNNING SALES PIPELINE: "
        f"{prospect['prospect_name']} @ {prospect['company']}"
    )
    print(f"{'=' * 60}")

    final_state = sales_pipeline.invoke(initial_state)

    print(f"\n{'=' * 60}")
    print("PIPELINE SUMMARY")
    print(f"{'=' * 60}")

    for msg in final_state["pipeline_messages"]:
        print(f"  - {msg}")

    print("\nFinal Result:")
    print(f"  Qualified: {final_state.get('is_qualified')}")
    print(f"  Score: {final_state.get('qualification_score')}/100")
    print(f"  CRM Updated: {final_state.get('crm_updated')}")

    if final_state.get("crm_record"):
        print(
            f"  CRM Record ID: "
            f"{final_state['crm_record'].get('id')}"
        )

    return final_state


def run_batch_pipeline(prospects: list) -> list:
    """
    Run the pipeline for multiple prospects sequentially.

    For parallel execution, use asyncio or a thread pool.
    """

    results = []

    for i, prospect in enumerate(prospects):
        print(
            f"\nProcessing prospect "
            f"{i + 1}/{len(prospects)}..."
        )

        result = run_sales_pipeline(prospect)
        results.append(result)

    return results


if __name__ == "__main__":
    sample_prospect = {
        "prospect_name": "Sarah Chen",
        "company": "Growthly",
        "role": "VP of Operations",
        "email": "sarah.chen@growthly.io",
        "linkedin_url": "https://linkedin.com/in/sarahchen"
    }

    result = run_sales_pipeline(sample_prospect)

    batch_prospects = [
        {
            "prospect_name": "Marcus Rivera",
            "company": "DataLayer",
            "role": "Head of Sales",
            "email": "marcus@datalayer.com",
            "linkedin_url": None
        },
        {
            "prospect_name": "Priya Nair",
            "company": "Loopform",
            "role": "Founder & CEO",
            "email": "priya@loopform.ai",
            "linkedin_url": "https://linkedin.com/in/priyanair"
        }
    ]

    batch_results = run_batch_pipeline(batch_prospects)

    print(
        f"\nBatch complete. "
        f"Processed {len(batch_results)} prospects."
    )

    qualified = [
        r for r in batch_results
        if r.get("is_qualified")
    ]

    print(
        f"Qualified: "
        f"{len(qualified)}/{len(batch_results)}"
    )
