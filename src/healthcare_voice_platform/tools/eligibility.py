"""Insurance eligibility verification tools.

In production these hit real payer APIs (EDI 270/271 transactions, payer-specific
REST endpoints, or clearinghouse APIs like Availity / Change Healthcare).  The
sandbox implementation returns realistic mock data so the voice agent can be
developed and tested end-to-end without live credentials.
"""

from __future__ import annotations

import datetime as _dt
from typing import Optional

from agents import function_tool


_MOCK_MEMBERS = {
    "ABC123456": {
        "member_id": "ABC123456",
        "member_name": "Jane Doe",
        "payer": "Aetna",
        "plan": "Aetna Choice POS II",
        "group_number": "GRP-88210",
        "effective_date": "2025-01-01",
        "termination_date": None,
        "copay_primary": 30,
        "copay_specialist": 50,
        "deductible": 1500,
        "deductible_met": 820,
        "out_of_pocket_max": 6000,
        "out_of_pocket_used": 1340,
        "coinsurance_pct": 20,
        "in_network": True,
        "status": "active",
    },
    "XYZ789012": {
        "member_id": "XYZ789012",
        "member_name": "John Smith",
        "payer": "UnitedHealthcare",
        "plan": "UHC Navigate Plus",
        "group_number": "GRP-55401",
        "effective_date": "2024-06-01",
        "termination_date": None,
        "copay_primary": 25,
        "copay_specialist": 45,
        "deductible": 2000,
        "deductible_met": 2000,
        "out_of_pocket_max": 7500,
        "out_of_pocket_used": 3200,
        "coinsurance_pct": 15,
        "in_network": True,
        "status": "active",
    },
    "DEF345678": {
        "member_id": "DEF345678",
        "member_name": "Maria Garcia",
        "payer": "Blue Cross Blue Shield",
        "plan": "BCBS PPO Silver",
        "group_number": "GRP-77120",
        "effective_date": "2025-01-01",
        "termination_date": "2025-06-30",
        "copay_primary": 40,
        "copay_specialist": 60,
        "deductible": 3000,
        "deductible_met": 500,
        "out_of_pocket_max": 8000,
        "out_of_pocket_used": 600,
        "coinsurance_pct": 30,
        "in_network": True,
        "status": "terminated",
    },
}


def _format_eligibility(m: dict) -> str:
    remaining_ded = max(0, m["deductible"] - m["deductible_met"])
    remaining_oop = max(0, m["out_of_pocket_max"] - m["out_of_pocket_used"])
    lines = [
        f"Member: {m['member_name']} ({m['member_id']})",
        f"Payer: {m['payer']}",
        f"Plan: {m['plan']} | Group: {m['group_number']}",
        f"Status: {m['status'].upper()}",
        f"Effective: {m['effective_date']} — {m['termination_date'] or 'ongoing'}",
        f"Copay: ${m['copay_primary']} primary / ${m['copay_specialist']} specialist",
        f"Deductible: ${m['deductible']} (${m['deductible_met']} met, ${remaining_ded} remaining)",
        f"Out-of-pocket max: ${m['out_of_pocket_max']} (${remaining_oop} remaining)",
        f"Coinsurance: {m['coinsurance_pct']}%",
        f"In-network: {'Yes' if m['in_network'] else 'No'}",
    ]
    return "\n".join(lines)


@function_tool
def check_eligibility(
    member_id: str,
    date_of_service: Optional[str] = None,
    service_type: Optional[str] = None,
) -> str:
    """Check a patient's insurance eligibility and benefits.
    Provide the payer member/subscriber ID (e.g. 'ABC123456').
    Optionally pass date_of_service as ISO date and service_type like 'office visit' or 'imaging'.
    Returns coverage status, copays, deductible, and out-of-pocket info.
    """
    member_id = (member_id or "").strip().upper()
    if not member_id:
        return "Please provide a member ID to check eligibility."

    m = _MOCK_MEMBERS.get(member_id)
    if not m:
        return f"No member found with ID '{member_id}'. Please verify the member ID and try again."

    dos = date_of_service or _dt.date.today().isoformat()
    header = f"Eligibility check for date of service {dos}"
    if service_type:
        header += f" (service: {service_type})"

    return f"{header}\n{'—' * 50}\n{_format_eligibility(m)}"


@function_tool
def check_eligibility_batch(member_ids: list[str]) -> str:
    """Check eligibility for multiple members at once.
    Provide a list of member/subscriber IDs.
    Returns a combined eligibility summary for all members.
    """
    if not member_ids:
        return "Please provide at least one member ID."

    results: list[str] = []
    for mid in member_ids:
        mid = (mid or "").strip().upper()
        m = _MOCK_MEMBERS.get(mid)
        if m:
            results.append(_format_eligibility(m))
        else:
            results.append(f"Member {mid}: NOT FOUND")
    return "\n\n".join(results)
