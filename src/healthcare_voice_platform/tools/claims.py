"""Claims status and submission tools.

Production implementations connect to payer EDI 837/835 pipelines or
clearinghouse REST APIs. The sandbox returns realistic mock data.
"""

from __future__ import annotations

import datetime as _dt
from typing import Optional

from agents import function_tool


_MOCK_CLAIMS = {
    "CLM-2025-001": {
        "claim_id": "CLM-2025-001",
        "member_id": "ABC123456",
        "member_name": "Jane Doe",
        "payer": "Aetna",
        "provider": "Dr. Sarah Chen, MD",
        "date_of_service": "2025-11-15",
        "date_submitted": "2025-11-16",
        "procedure_codes": ["99213", "85025"],
        "diagnosis_codes": ["Z00.00", "R53.83"],
        "billed_amount": 350.00,
        "allowed_amount": 280.00,
        "paid_amount": 224.00,
        "patient_responsibility": 56.00,
        "status": "paid",
        "adjudication_date": "2025-12-01",
        "denial_reason": None,
        "check_number": "ACH-88412",
    },
    "CLM-2025-002": {
        "claim_id": "CLM-2025-002",
        "member_id": "XYZ789012",
        "member_name": "John Smith",
        "payer": "UnitedHealthcare",
        "provider": "Metro Imaging Center",
        "date_of_service": "2026-01-10",
        "date_submitted": "2026-01-11",
        "procedure_codes": ["72148"],
        "diagnosis_codes": ["M54.5"],
        "billed_amount": 2800.00,
        "allowed_amount": 0.00,
        "paid_amount": 0.00,
        "patient_responsibility": 0.00,
        "status": "denied",
        "adjudication_date": "2026-02-01",
        "denial_reason": "Prior authorization required (CO-197). Obtain auth and resubmit.",
        "check_number": None,
    },
    "CLM-2025-003": {
        "claim_id": "CLM-2025-003",
        "member_id": "ABC123456",
        "member_name": "Jane Doe",
        "payer": "Aetna",
        "provider": "CityLab Diagnostics",
        "date_of_service": "2026-02-20",
        "date_submitted": "2026-02-21",
        "procedure_codes": ["80053", "85025"],
        "diagnosis_codes": ["E11.9"],
        "billed_amount": 420.00,
        "allowed_amount": None,
        "paid_amount": None,
        "patient_responsibility": None,
        "status": "in_review",
        "adjudication_date": None,
        "denial_reason": None,
        "check_number": None,
    },
}


def _format_claim(c: dict) -> str:
    lines = [
        f"Claim: {c['claim_id']}",
        f"Member: {c['member_name']} ({c['member_id']})",
        f"Payer: {c['payer']}",
        f"Provider: {c['provider']}",
        f"DOS: {c['date_of_service']} | Submitted: {c['date_submitted']}",
        f"CPT: {', '.join(c['procedure_codes'])} | ICD-10: {', '.join(c['diagnosis_codes'])}",
        f"Billed: ${c['billed_amount']:.2f}",
        f"Status: {c['status'].upper()}",
    ]
    if c["status"] == "paid":
        lines.extend([
            f"Allowed: ${c['allowed_amount']:.2f}",
            f"Paid: ${c['paid_amount']:.2f} (Check: {c['check_number']})",
            f"Patient responsibility: ${c['patient_responsibility']:.2f}",
        ])
    elif c["status"] == "denied":
        lines.append(f"Denial reason: {c['denial_reason']}")
    elif c["status"] == "in_review":
        lines.append("Claim is currently under payer review. No adjudication date yet.")

    return "\n".join(lines)


@function_tool
def check_claim_status(claim_id: str) -> str:
    """Look up the status of a healthcare claim.
    Provide the claim reference number (e.g. 'CLM-2025-001').
    Returns claim status, payment details, or denial reason.
    """
    claim_id = (claim_id or "").strip().upper()
    c = _MOCK_CLAIMS.get(claim_id)
    if not c:
        return f"No claim found with ID '{claim_id}'. Verify the claim number and try again."
    return _format_claim(c)


@function_tool
def search_claims(
    member_id: Optional[str] = None,
    status: Optional[str] = None,
    date_from: Optional[str] = None,
    date_to: Optional[str] = None,
) -> str:
    """Search claims by member ID, status, or date range.
    Filter by member_id, status ('paid', 'denied', 'in_review', 'submitted'),
    date_from and date_to (ISO dates for date-of-service range).
    """
    results = list(_MOCK_CLAIMS.values())

    if member_id:
        mid = member_id.strip().upper()
        results = [c for c in results if c["member_id"] == mid]
    if status:
        results = [c for c in results if c["status"] == status.lower().strip()]
    if date_from:
        results = [c for c in results if c["date_of_service"] >= date_from]
    if date_to:
        results = [c for c in results if c["date_of_service"] <= date_to]

    if not results:
        return "No claims found matching the given criteria."

    return f"Found {len(results)} claim(s):\n\n" + "\n\n".join(_format_claim(c) for c in results)


@function_tool
def submit_claim(
    member_id: str,
    provider_name: str,
    procedure_codes: list[str],
    diagnosis_codes: list[str],
    date_of_service: str,
    billed_amount: float,
) -> str:
    """Submit a new claim to the payer (sandbox).
    Provide member_id, provider_name, list of CPT procedure_codes,
    list of ICD-10 diagnosis_codes, date_of_service (ISO), and billed_amount.
    Returns a confirmation with a generated claim ID.
    """
    new_id = f"CLM-{_dt.date.today().year}-{len(_MOCK_CLAIMS) + 1:03d}"
    return (
        f"Claim submitted successfully.\n"
        f"Claim ID: {new_id}\n"
        f"Member: {member_id}\n"
        f"Provider: {provider_name}\n"
        f"CPT: {', '.join(procedure_codes)}\n"
        f"ICD-10: {', '.join(diagnosis_codes)}\n"
        f"DOS: {date_of_service}\n"
        f"Billed: ${billed_amount:.2f}\n"
        f"Status: SUBMITTED — expect adjudication within 14-30 business days."
    )
