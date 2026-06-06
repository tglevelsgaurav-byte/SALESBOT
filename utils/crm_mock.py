import json
import os
from datetime import datetime

CRM_FILE = "crm_records.json"

def write_to_crm(record: dict) -> dict:
    """
    Mock CRM write function.

    In production, replace this with your CRM SDK call.

    HubSpot example:
        hubspot_client.crm.contacts.basic_api.create(
            SimplePublicObjectInput(properties=record)
        )

    Salesforce example:
        sf.Contact.create(record)
    """

    # Load existing records
    records = []

    if os.path.exists(CRM_FILE):

        with open(CRM_FILE, "r") as f:

            try:
                records = json.load(f)

            except json.JSONDecodeError:
                records = []

    # Add new record with metadata
    crm_record = {
        "id": f"LEAD-{len(records) + 1:04d}",
        "created_at": datetime.utcnow().isoformat(),
        "status": "qualified",
        **record
    }

    records.append(crm_record)

    # Write back
    with open(CRM_FILE, "w") as f:
        json.dump(records, f, indent=2)

    print(
        f"[CRM] Written record with ID: "
        f"{crm_record['id']}"
    )

    return crm_record