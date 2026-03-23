from .eligibility import check_eligibility, check_eligibility_batch
from .claims import check_claim_status, submit_claim, search_claims
from .prior_auth import check_prior_auth_status, submit_prior_auth, get_prior_auth_requirements
from .pharmacy import check_pharmacy_benefits, check_drug_formulary, find_pharmacy
from .provider import search_providers, verify_provider_network_status, get_provider_details
from .coding import lookup_icd10, lookup_cpt, lookup_hcpcs, map_diagnosis_to_codes
from .web import web_search, web_fetch, get_time

ELIGIBILITY_TOOLS = [check_eligibility, check_eligibility_batch]
CLAIMS_TOOLS = [check_claim_status, submit_claim, search_claims]
PRIOR_AUTH_TOOLS = [check_prior_auth_status, submit_prior_auth, get_prior_auth_requirements]
PHARMACY_TOOLS = [check_pharmacy_benefits, check_drug_formulary, find_pharmacy]
PROVIDER_TOOLS = [search_providers, verify_provider_network_status, get_provider_details]
CODING_TOOLS = [lookup_icd10, lookup_cpt, lookup_hcpcs, map_diagnosis_to_codes]
WEB_TOOLS = [web_search, web_fetch, get_time]

ALL_TOOLS = (
    ELIGIBILITY_TOOLS
    + CLAIMS_TOOLS
    + PRIOR_AUTH_TOOLS
    + PHARMACY_TOOLS
    + PROVIDER_TOOLS
    + CODING_TOOLS
    + WEB_TOOLS
)

__all__ = [
    "check_eligibility",
    "check_eligibility_batch",
    "check_claim_status",
    "submit_claim",
    "search_claims",
    "check_prior_auth_status",
    "submit_prior_auth",
    "get_prior_auth_requirements",
    "check_pharmacy_benefits",
    "check_drug_formulary",
    "find_pharmacy",
    "search_providers",
    "verify_provider_network_status",
    "get_provider_details",
    "lookup_icd10",
    "lookup_cpt",
    "lookup_hcpcs",
    "map_diagnosis_to_codes",
    "web_search",
    "web_fetch",
    "get_time",
    "ELIGIBILITY_TOOLS",
    "CLAIMS_TOOLS",
    "PRIOR_AUTH_TOOLS",
    "PHARMACY_TOOLS",
    "PROVIDER_TOOLS",
    "CODING_TOOLS",
    "WEB_TOOLS",
    "ALL_TOOLS",
]
