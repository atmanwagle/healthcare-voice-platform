"""Provider directory and network status tools."""

from __future__ import annotations

from typing import Optional

from agents import function_tool


_MOCK_PROVIDERS = [
    {
        "npi": "1234567890",
        "name": "Dr. Sarah Chen, MD",
        "specialty": "Internal Medicine",
        "subspecialty": None,
        "practice": "Bay Area Primary Care",
        "address": "100 Van Ness Ave Ste 300, San Francisco, CA 94102",
        "phone": "(415) 555-0101",
        "fax": "(415) 555-0102",
        "accepting_new_patients": True,
        "languages": ["English", "Mandarin"],
        "networks": ["Aetna", "UnitedHealthcare", "BCBS", "Cigna"],
        "hospital_affiliations": ["UCSF Medical Center", "Zuckerberg SF General"],
        "board_certified": True,
        "gender": "Female",
        "rating": 4.7,
    },
    {
        "npi": "2345678901",
        "name": "Dr. James Park, MD",
        "specialty": "Orthopedic Surgery",
        "subspecialty": "Sports Medicine",
        "practice": "Pacific Orthopedics",
        "address": "2100 Webster St Ste 400, San Francisco, CA 94115",
        "phone": "(415) 555-0201",
        "fax": "(415) 555-0202",
        "accepting_new_patients": True,
        "languages": ["English", "Korean"],
        "networks": ["UnitedHealthcare", "Aetna", "Cigna"],
        "hospital_affiliations": ["California Pacific Medical Center"],
        "board_certified": True,
        "gender": "Male",
        "rating": 4.5,
    },
    {
        "npi": "3456789012",
        "name": "Dr. Alan Rivera, MD",
        "specialty": "Rheumatology",
        "subspecialty": None,
        "practice": "SF Rheumatology Associates",
        "address": "450 Sutter St Ste 800, San Francisco, CA 94108",
        "phone": "(415) 555-0301",
        "fax": "(415) 555-0302",
        "accepting_new_patients": False,
        "languages": ["English", "Spanish"],
        "networks": ["BCBS", "Aetna", "Cigna", "Humana"],
        "hospital_affiliations": ["UCSF Medical Center"],
        "board_certified": True,
        "gender": "Male",
        "rating": 4.8,
    },
    {
        "npi": "4567890123",
        "name": "Dr. Priya Patel, MD",
        "specialty": "Cardiology",
        "subspecialty": "Interventional Cardiology",
        "practice": "Heart & Vascular Institute",
        "address": "505 Parnassus Ave Ste 1200, San Francisco, CA 94143",
        "phone": "(415) 555-0401",
        "fax": "(415) 555-0402",
        "accepting_new_patients": True,
        "languages": ["English", "Hindi", "Gujarati"],
        "networks": ["UnitedHealthcare", "Aetna", "BCBS", "Cigna", "Humana"],
        "hospital_affiliations": ["UCSF Medical Center", "California Pacific Medical Center"],
        "board_certified": True,
        "gender": "Female",
        "rating": 4.9,
    },
    {
        "npi": "5678901234",
        "name": "Metro Imaging Center",
        "specialty": "Diagnostic Radiology",
        "subspecialty": None,
        "practice": "Metro Imaging Center",
        "address": "1600 Divisadero St Ste 100, San Francisco, CA 94115",
        "phone": "(415) 555-0501",
        "fax": "(415) 555-0502",
        "accepting_new_patients": True,
        "languages": ["English", "Spanish", "Tagalog"],
        "networks": ["Aetna", "UnitedHealthcare", "BCBS", "Cigna", "Humana"],
        "hospital_affiliations": [],
        "board_certified": True,
        "gender": None,
        "rating": 4.3,
    },
]


def _format_provider(p: dict) -> str:
    lines = [
        f"{p['name']} (NPI: {p['npi']})",
        f"Specialty: {p['specialty']}" + (f" — {p['subspecialty']}" if p['subspecialty'] else ""),
        f"Practice: {p['practice']}",
        f"Address: {p['address']}",
        f"Phone: {p['phone']} | Fax: {p['fax']}",
        f"Accepting new patients: {'Yes' if p['accepting_new_patients'] else 'No'}",
        f"Languages: {', '.join(p['languages'])}",
        f"Networks: {', '.join(p['networks'])}",
        f"Board certified: {'Yes' if p['board_certified'] else 'No'}",
        f"Rating: {p['rating']}/5.0",
    ]
    if p["hospital_affiliations"]:
        lines.append(f"Hospital affiliations: {', '.join(p['hospital_affiliations'])}")
    return "\n".join(lines)


@function_tool
def search_providers(
    specialty: Optional[str] = None,
    name: Optional[str] = None,
    location: Optional[str] = None,
    payer: Optional[str] = None,
    accepting_new: bool = False,
) -> str:
    """Search the provider directory.
    Filter by specialty (e.g. 'Cardiology'), name, location (city/zip),
    payer (insurance network), and accepting_new (only providers accepting new patients).
    """
    results = list(_MOCK_PROVIDERS)

    if specialty:
        s = specialty.lower()
        results = [p for p in results if s in p["specialty"].lower() or (p["subspecialty"] and s in p["subspecialty"].lower())]
    if name:
        n = name.lower()
        results = [p for p in results if n in p["name"].lower()]
    if payer:
        pay = payer.lower()
        results = [p for p in results if any(pay in net.lower() for net in p["networks"])]
    if accepting_new:
        results = [p for p in results if p["accepting_new_patients"]]

    if not results:
        return "No providers found matching the criteria. Try broadening your search."

    return f"Found {len(results)} provider(s):\n\n" + "\n\n".join(_format_provider(p) for p in results)


@function_tool
def verify_provider_network_status(npi: str, payer_name: str) -> str:
    """Verify whether a specific provider is in-network for a given payer.
    Provide the provider's NPI number and insurance payer name.
    """
    provider = None
    for p in _MOCK_PROVIDERS:
        if p["npi"] == npi.strip():
            provider = p
            break

    if not provider:
        return f"No provider found with NPI '{npi}'."

    in_network = any(payer_name.lower() in net.lower() for net in provider["networks"])
    status = "IN-NETWORK" if in_network else "OUT-OF-NETWORK"
    return (
        f"Provider: {provider['name']} (NPI: {provider['npi']})\n"
        f"Payer: {payer_name}\n"
        f"Network status: {status}\n"
        f"Accepting new patients: {'Yes' if provider['accepting_new_patients'] else 'No'}"
    )


@function_tool
def get_provider_details(npi: str) -> str:
    """Get detailed information about a provider by NPI number."""
    for p in _MOCK_PROVIDERS:
        if p["npi"] == npi.strip():
            return _format_provider(p)
    return f"No provider found with NPI '{npi}'."
