"""Prior authorization tools.

Prior auth is one of the most time-consuming workflows in healthcare operations.
These tools check requirements, submit requests, and track status across payers.
"""

from __future__ import annotations

from typing import Optional

from agents import function_tool


_MOCK_PRIOR_AUTHS = {
    "PA-2026-0100": {
        "auth_id": "PA-2026-0100",
        "member_id": "XYZ789012",
        "member_name": "John Smith",
        "payer": "UnitedHealthcare",
        "requesting_provider": "Dr. James Park, MD",
        "procedure_code": "72148",
        "procedure_desc": "MRI lumbar spine without contrast",
        "diagnosis_code": "M54.5",
        "diagnosis_desc": "Low back pain",
        "status": "approved",
        "decision_date": "2026-02-15",
        "valid_from": "2026-02-15",
        "valid_through": "2026-05-15",
        "auth_number": "UHC-AUTH-553291",
        "notes": "Approved for 1 unit. Must be performed at in-network facility.",
    },
    "PA-2026-0101": {
        "auth_id": "PA-2026-0101",
        "member_id": "ABC123456",
        "member_name": "Jane Doe",
        "payer": "Aetna",
        "requesting_provider": "Dr. Sarah Chen, MD",
        "procedure_code": "27447",
        "procedure_desc": "Total knee arthroplasty",
        "diagnosis_code": "M17.11",
        "diagnosis_desc": "Primary osteoarthritis, right knee",
        "status": "pending_review",
        "decision_date": None,
        "valid_from": None,
        "valid_through": None,
        "auth_number": None,
        "notes": "Submitted 2026-03-10. Peer-to-peer review may be required.",
    },
    "PA-2026-0102": {
        "auth_id": "PA-2026-0102",
        "member_id": "DEF345678",
        "member_name": "Maria Garcia",
        "payer": "Blue Cross Blue Shield",
        "requesting_provider": "Dr. Alan Rivera, MD",
        "procedure_code": "20610",
        "procedure_desc": "Arthrocentesis, major joint",
        "diagnosis_code": "M25.561",
        "diagnosis_desc": "Pain in right knee",
        "status": "denied",
        "decision_date": "2026-03-05",
        "valid_from": None,
        "valid_through": None,
        "auth_number": None,
        "notes": "Denied: conservative treatment not documented. Appeal with 6 weeks PT notes.",
    },
}

_AUTH_REQUIREMENTS = {
    "72148": {
        "procedure": "MRI lumbar spine",
        "payers_requiring_auth": ["UnitedHealthcare", "Aetna", "Cigna"],
        "typical_turnaround": "3-5 business days",
        "clinical_criteria": [
            "Documented failure of 6 weeks conservative therapy",
            "Physical exam findings consistent with radiculopathy",
            "Or: red flag symptoms (cauda equina, progressive neuro deficit)",
        ],
        "required_documents": [
            "Office visit notes (last 6 weeks)",
            "Physical therapy notes (if applicable)",
            "Prior imaging results",
        ],
    },
    "27447": {
        "procedure": "Total knee arthroplasty",
        "payers_requiring_auth": ["Aetna", "UnitedHealthcare", "BCBS", "Cigna", "Humana"],
        "typical_turnaround": "5-10 business days",
        "clinical_criteria": [
            "Radiographic evidence of severe joint space narrowing",
            "Failure of at least 3 months conservative treatment",
            "BMI documented (some payers require < 40)",
            "Functional limitation scoring (e.g., KOOS)",
        ],
        "required_documents": [
            "Recent X-ray report",
            "Office visit notes showing conservative treatment history",
            "Physical therapy records",
            "Specialist consultation notes",
        ],
    },
}


def _format_auth(a: dict) -> str:
    lines = [
        f"Prior Auth: {a['auth_id']}",
        f"Member: {a['member_name']} ({a['member_id']})",
        f"Payer: {a['payer']}",
        f"Provider: {a['requesting_provider']}",
        f"Procedure: {a['procedure_code']} — {a['procedure_desc']}",
        f"Diagnosis: {a['diagnosis_code']} — {a['diagnosis_desc']}",
        f"Status: {a['status'].upper().replace('_', ' ')}",
    ]
    if a["auth_number"]:
        lines.append(f"Auth #: {a['auth_number']}")
    if a["valid_from"]:
        lines.append(f"Valid: {a['valid_from']} through {a['valid_through']}")
    if a["notes"]:
        lines.append(f"Notes: {a['notes']}")
    return "\n".join(lines)


@function_tool
def check_prior_auth_status(auth_id: Optional[str] = None, member_id: Optional[str] = None) -> str:
    """Check the status of a prior authorization request.
    Provide auth_id (e.g. 'PA-2026-0100') or member_id to find all their auths.
    Returns current auth status, decision details, and any notes.
    """
    if auth_id:
        a = _MOCK_PRIOR_AUTHS.get(auth_id.strip().upper())
        if a:
            return _format_auth(a)
        return f"No prior authorization found with ID '{auth_id}'."

    if member_id:
        mid = member_id.strip().upper()
        matches = [a for a in _MOCK_PRIOR_AUTHS.values() if a["member_id"] == mid]
        if matches:
            return f"Found {len(matches)} auth(s) for member {mid}:\n\n" + "\n\n".join(
                _format_auth(a) for a in matches
            )
        return f"No prior authorizations found for member '{mid}'."

    return "Please provide either an auth_id or member_id."


@function_tool
def get_prior_auth_requirements(procedure_code: str, payer_name: Optional[str] = None) -> str:
    """Look up prior authorization requirements for a procedure.
    Provide a CPT code (e.g. '72148' for lumbar MRI).
    Optionally provide payer_name to check if auth is required for that payer.
    Returns clinical criteria, required documents, and turnaround time.
    """
    code = procedure_code.strip()
    reqs = _AUTH_REQUIREMENTS.get(code)
    if not reqs:
        return (
            f"No specific prior auth requirements on file for CPT {code}. "
            "This may not require prior auth, or requirements may vary by payer. "
            "Contact the payer directly to confirm."
        )

    lines = [
        f"Prior Auth Requirements for CPT {code} — {reqs['procedure']}",
        f"Payers requiring auth: {', '.join(reqs['payers_requiring_auth'])}",
        f"Typical turnaround: {reqs['typical_turnaround']}",
        "",
        "Clinical criteria:",
    ]
    for c in reqs["clinical_criteria"]:
        lines.append(f"  - {c}")
    lines.append("")
    lines.append("Required documents:")
    for d in reqs["required_documents"]:
        lines.append(f"  - {d}")

    if payer_name:
        needs_auth = any(p.lower() in payer_name.lower() for p in reqs["payers_requiring_auth"])
        lines.append("")
        if needs_auth:
            lines.append(f"{payer_name} DOES require prior authorization for this procedure.")
        else:
            lines.append(f"{payer_name} may NOT require prior auth — verify directly with the payer.")

    return "\n".join(lines)


@function_tool
def submit_prior_auth(
    member_id: str,
    provider_name: str,
    procedure_code: str,
    diagnosis_code: str,
    clinical_notes: str,
) -> str:
    """Submit a new prior authorization request (sandbox).
    Provide member_id, provider_name, CPT procedure_code,
    ICD-10 diagnosis_code, and a brief clinical_notes justification.
    Returns a confirmation with a generated auth request ID.
    """
    new_id = f"PA-2026-{len(_MOCK_PRIOR_AUTHS) + 103:04d}"
    return (
        f"Prior authorization request submitted.\n"
        f"Auth Request ID: {new_id}\n"
        f"Member: {member_id}\n"
        f"Provider: {provider_name}\n"
        f"Procedure: CPT {procedure_code}\n"
        f"Diagnosis: ICD-10 {diagnosis_code}\n"
        f"Status: SUBMITTED — expect determination within 3-10 business days.\n"
        f"Track status with: check_prior_auth_status(auth_id='{new_id}')"
    )
