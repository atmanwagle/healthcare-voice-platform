"""Pharmacy benefits and formulary tools."""

from __future__ import annotations

from typing import Optional

from agents import function_tool


_MOCK_FORMULARY = {
    "metformin": {
        "drug_name": "Metformin HCl",
        "generic": True,
        "brand_names": ["Glucophage", "Glumetza"],
        "tier": 1,
        "tier_label": "Preferred Generic",
        "copay_30day": 5,
        "copay_90day": 10,
        "prior_auth_required": False,
        "step_therapy": False,
        "quantity_limit": "180 tablets / 30 days",
        "therapeutic_class": "Biguanides",
        "covered": True,
    },
    "ozempic": {
        "drug_name": "Ozempic (semaglutide)",
        "generic": False,
        "brand_names": ["Ozempic"],
        "tier": 3,
        "tier_label": "Non-Preferred Brand",
        "copay_30day": 150,
        "copay_90day": 400,
        "prior_auth_required": True,
        "step_therapy": True,
        "step_therapy_detail": "Must trial and fail metformin for 90 days first",
        "quantity_limit": "1 pen (4 doses) / 28 days",
        "therapeutic_class": "GLP-1 Receptor Agonists",
        "covered": True,
    },
    "humira": {
        "drug_name": "Humira (adalimumab)",
        "generic": False,
        "brand_names": ["Humira"],
        "tier": 4,
        "tier_label": "Specialty",
        "copay_30day": 250,
        "copay_90day": None,
        "prior_auth_required": True,
        "step_therapy": True,
        "step_therapy_detail": "Must trial and fail at least 1 conventional DMARD",
        "quantity_limit": "2 pens / 28 days",
        "therapeutic_class": "TNF Inhibitors",
        "covered": True,
    },
    "wegovy": {
        "drug_name": "Wegovy (semaglutide)",
        "generic": False,
        "brand_names": ["Wegovy"],
        "tier": None,
        "tier_label": "Not covered",
        "copay_30day": None,
        "copay_90day": None,
        "prior_auth_required": False,
        "step_therapy": False,
        "quantity_limit": None,
        "therapeutic_class": "GLP-1 Receptor Agonists (weight management)",
        "covered": False,
        "exclusion_reason": "Weight-loss medications excluded under this plan",
    },
    "lisinopril": {
        "drug_name": "Lisinopril",
        "generic": True,
        "brand_names": ["Prinivil", "Zestril"],
        "tier": 1,
        "tier_label": "Preferred Generic",
        "copay_30day": 5,
        "copay_90day": 10,
        "prior_auth_required": False,
        "step_therapy": False,
        "quantity_limit": "90 tablets / 30 days",
        "therapeutic_class": "ACE Inhibitors",
        "covered": True,
    },
    "eliquis": {
        "drug_name": "Eliquis (apixaban)",
        "generic": False,
        "brand_names": ["Eliquis"],
        "tier": 2,
        "tier_label": "Preferred Brand",
        "copay_30day": 45,
        "copay_90day": 120,
        "prior_auth_required": False,
        "step_therapy": False,
        "quantity_limit": "60 tablets / 30 days",
        "therapeutic_class": "Direct Oral Anticoagulants",
        "covered": True,
    },
}

_MOCK_PHARMACIES = [
    {
        "name": "CVS Pharmacy #4521",
        "address": "1200 Market St, San Francisco, CA 94103",
        "phone": "(415) 555-0142",
        "type": "retail",
        "in_network": True,
        "specialty": False,
        "hours": "Mon-Fri 8am-9pm, Sat-Sun 9am-6pm",
    },
    {
        "name": "Walgreens #7810",
        "address": "890 Van Ness Ave, San Francisco, CA 94109",
        "phone": "(415) 555-0198",
        "type": "retail",
        "in_network": True,
        "specialty": False,
        "hours": "Mon-Sun 7am-10pm",
    },
    {
        "name": "BrightSpring Specialty Pharmacy",
        "address": "450 Sutter St Ste 200, San Francisco, CA 94108",
        "phone": "(800) 555-0177",
        "type": "specialty",
        "in_network": True,
        "specialty": True,
        "hours": "Mon-Fri 8am-6pm",
    },
    {
        "name": "Costco Pharmacy #1221",
        "address": "450 10th St, San Francisco, CA 94103",
        "phone": "(415) 555-0155",
        "type": "retail",
        "in_network": True,
        "specialty": False,
        "hours": "Mon-Fri 10am-8:30pm, Sat 9:30am-6pm, Sun 10am-6pm",
    },
]


@function_tool
def check_drug_formulary(drug_name: str, plan_name: Optional[str] = None) -> str:
    """Check if a medication is on formulary and get coverage details.
    Provide the medication name (generic or brand, e.g. 'metformin', 'Ozempic').
    Returns formulary tier, copay, prior auth and step therapy requirements.
    """
    key = drug_name.strip().lower()
    drug = _MOCK_FORMULARY.get(key)
    if not drug:
        for k, v in _MOCK_FORMULARY.items():
            if key in k or any(key in b.lower() for b in v.get("brand_names", [])):
                drug = v
                break
    if not drug:
        return (
            f"'{drug_name}' not found in the formulary database. "
            "It may be listed under a different name, or not covered. "
            "Contact the payer's pharmacy benefits line for confirmation."
        )

    lines = [
        f"Drug: {drug['drug_name']}",
        f"Generic: {'Yes' if drug['generic'] else 'No'}",
        f"Therapeutic class: {drug['therapeutic_class']}",
    ]
    if drug["covered"]:
        lines.extend([
            f"Formulary tier: {drug['tier']} — {drug['tier_label']}",
            f"Copay: ${drug['copay_30day']} (30-day)" + (f" / ${drug['copay_90day']} (90-day)" if drug['copay_90day'] else ""),
            f"Prior auth required: {'Yes' if drug['prior_auth_required'] else 'No'}",
            f"Step therapy: {'Yes' if drug['step_therapy'] else 'No'}",
        ])
        if drug.get("step_therapy_detail"):
            lines.append(f"  Step therapy detail: {drug['step_therapy_detail']}")
        if drug.get("quantity_limit"):
            lines.append(f"Quantity limit: {drug['quantity_limit']}")
    else:
        lines.append("Coverage: NOT COVERED")
        if drug.get("exclusion_reason"):
            lines.append(f"Reason: {drug['exclusion_reason']}")

    return "\n".join(lines)


@function_tool
def check_pharmacy_benefits(member_id: str) -> str:
    """Check a member's pharmacy benefit summary.
    Provide the payer member ID. Returns tier structure, deductible, and copay summary.
    """
    member_id = (member_id or "").strip().upper()
    return (
        f"Pharmacy Benefits Summary for Member {member_id}\n"
        f"{'—' * 45}\n"
        "Tier 1 (Preferred Generic): $5 copay\n"
        "Tier 2 (Preferred Brand): $45 copay\n"
        "Tier 3 (Non-Preferred Brand): $150 copay\n"
        "Tier 4 (Specialty): $250 copay or 20% coinsurance\n"
        "Pharmacy deductible: $200 (individual)\n"
        "Mail-order: 90-day supply at 2x copay\n"
        "Specialty medications must be filled through designated specialty pharmacy."
    )


@function_tool
def find_pharmacy(
    location: Optional[str] = None,
    specialty: bool = False,
    in_network_only: bool = True,
) -> str:
    """Find nearby pharmacies.
    Optionally filter by location (city/zip), specialty (True for specialty pharmacies),
    and in_network_only (default True).
    """
    results = _MOCK_PHARMACIES
    if specialty:
        results = [p for p in results if p["specialty"]]
    if in_network_only:
        results = [p for p in results if p["in_network"]]

    if not results:
        return "No pharmacies found matching the criteria."

    lines: list[str] = []
    for p in results:
        lines.append(
            f"{p['name']}\n"
            f"  {p['address']}\n"
            f"  Phone: {p['phone']}\n"
            f"  Type: {p['type']} | In-network: {'Yes' if p['in_network'] else 'No'}\n"
            f"  Hours: {p['hours']}"
        )
    return "\n\n".join(lines)
