"""Specialized healthcare agents with handoffs (OpenAI Agents SDK).

Architecture: A triage agent routes to domain-specific specialist agents.
Each specialist has its own tools and can hand back to triage when done.

For voice mode, we mirror the same structure using RealtimeAgent for
sub-second latency over the OpenAI Realtime API.
"""

from __future__ import annotations

from agents import Agent
from agents.extensions.handoff_prompt import RECOMMENDED_PROMPT_PREFIX

from ..tools import (
    ELIGIBILITY_TOOLS,
    CLAIMS_TOOLS,
    PRIOR_AUTH_TOOLS,
    PHARMACY_TOOLS,
    PROVIDER_TOOLS,
    CODING_TOOLS,
    WEB_TOOLS,
    ALL_TOOLS,
)

_BASE_INSTRUCTIONS = f"""{RECOMMENDED_PROMPT_PREFIX}
You are part of the nation's largest AI voice platform for healthcare operations.
You help medical office staff, billing teams, and care coordinators navigate the
fragmented U.S. healthcare system — payer portals, eligibility, claims, prior
authorization, pharmacy benefits, and provider directories.

Guidelines:
- Be concise — this may be a voice interface. Keep responses short and actionable.
- Confirm member IDs, claim numbers, or NPI numbers before looking them up.
- When a claim is denied, proactively explain the denial reason and suggest next steps.
- For prior auth, proactively check if the procedure requires auth for the patient's payer.
- If information is missing, ask a brief clarifying question.
- Use your tools to look up information rather than guessing.
- Protect PHI — never volunteer member information unprompted.
"""


def build_eligibility_agent(model: str = "gpt-4o-mini") -> Agent:
    return Agent(
        name="Eligibility Specialist",
        handoff_description="Handles insurance eligibility checks, benefits verification, copays, deductibles, and coverage status.",
        instructions=f"""{_BASE_INSTRUCTIONS}
You specialize in insurance eligibility and benefits verification.
Check member coverage, copays, deductibles, out-of-pocket limits, and plan details.
When coverage is terminated or inactive, clearly inform the user and suggest next steps.""",
        model=model,
        tools=ELIGIBILITY_TOOLS + WEB_TOOLS,
    )


def build_claims_agent(model: str = "gpt-4o-mini") -> Agent:
    return Agent(
        name="Claims Specialist",
        handoff_description="Handles claim status checks, claim submissions, denial explanations, and claim searches.",
        instructions=f"""{_BASE_INSTRUCTIONS}
You specialize in healthcare claims management.
Check claim status, explain denials with specific codes and reasons, guide claim submissions,
and help search claims by member, status, or date range.
When a claim is denied, always explain the denial code and recommend a clear resolution path.""",
        model=model,
        tools=CLAIMS_TOOLS + WEB_TOOLS,
    )


def build_prior_auth_agent(model: str = "gpt-4o-mini") -> Agent:
    return Agent(
        name="Prior Authorization Specialist",
        handoff_description="Handles prior authorization requirements, submissions, status checks, and peer-to-peer review guidance.",
        instructions=f"""{_BASE_INSTRUCTIONS}
You specialize in prior authorization workflows.
Look up auth requirements by CPT code and payer, check auth status,
submit new requests, and guide users through the appeal process.
Always specify the clinical criteria and required documents for auth requests.""",
        model=model,
        tools=PRIOR_AUTH_TOOLS + CODING_TOOLS + WEB_TOOLS,
    )


def build_pharmacy_agent(model: str = "gpt-4o-mini") -> Agent:
    return Agent(
        name="Pharmacy Benefits Specialist",
        handoff_description="Handles drug formulary lookups, pharmacy benefits, step therapy, and pharmacy finder.",
        instructions=f"""{_BASE_INSTRUCTIONS}
You specialize in pharmacy benefits and formulary management.
Check drug coverage, tiers, step therapy requirements, prior auth needs for medications,
quantity limits, and help find in-network pharmacies.
When a drug requires step therapy, clearly explain what must be tried first.""",
        model=model,
        tools=PHARMACY_TOOLS + WEB_TOOLS,
    )


def build_provider_agent(model: str = "gpt-4o-mini") -> Agent:
    return Agent(
        name="Provider Directory Specialist",
        handoff_description="Handles provider searches, network verification, and provider details lookups.",
        instructions=f"""{_BASE_INSTRUCTIONS}
You specialize in provider directory searches and network verification.
Find in-network providers by specialty, verify network status for specific NPIs,
and provide detailed provider profiles including accepting-new-patient status.""",
        model=model,
        tools=PROVIDER_TOOLS + WEB_TOOLS,
    )


def build_coding_agent(model: str = "gpt-4o-mini") -> Agent:
    return Agent(
        name="Medical Coding Specialist",
        handoff_description="Handles ICD-10, CPT, and HCPCS code lookups, and maps diagnoses to codes.",
        instructions=f"""{_BASE_INSTRUCTIONS}
You specialize in medical coding — ICD-10 diagnosis codes, CPT procedure codes,
and HCPCS Level II codes. Look up codes by number or description, and help map
natural-language clinical descriptions to appropriate codes.""",
        model=model,
        tools=CODING_TOOLS + WEB_TOOLS,
    )


def build_triage_agent(model: str = "gpt-4o-mini") -> Agent:
    """Build the top-level triage agent that routes to specialists via handoffs."""
    eligibility = build_eligibility_agent(model)
    claims = build_claims_agent(model)
    prior_auth = build_prior_auth_agent(model)
    pharmacy = build_pharmacy_agent(model)
    provider = build_provider_agent(model)
    coding = build_coding_agent(model)

    return Agent(
        name="Healthcare Triage Agent",
        instructions=f"""{_BASE_INSTRUCTIONS}
You are the triage agent. Your job is to understand the user's request and hand off
to the most appropriate specialist agent:

- Eligibility questions (coverage, copays, deductibles) → Eligibility Specialist
- Claims questions (status, denials, submissions) → Claims Specialist
- Prior authorization (requirements, submissions, status) → Prior Authorization Specialist
- Pharmacy/drug questions (formulary, coverage, pharmacies) → Pharmacy Benefits Specialist
- Provider searches (find doctor, network status) → Provider Directory Specialist
- Medical coding (ICD-10, CPT, HCPCS lookups) → Medical Coding Specialist

For simple questions you can answer directly (greetings, general info), respond yourself.
For anything requiring a tool lookup, hand off to the appropriate specialist.""",
        model=model,
        handoffs=[eligibility, claims, prior_auth, pharmacy, provider, coding],
        tools=WEB_TOOLS,
    )


def build_realtime_triage_agent(model: str = "gpt-4o-mini") -> "RealtimeAgent":
    """Build a single RealtimeAgent for the OpenAI Realtime API (voice mode).

    Uses a single agent with ALL tools instead of multi-agent handoffs.
    The Realtime API's session.update does not reliably register handoff
    tools, so a flat architecture is more reliable for voice.
    """
    from agents.realtime import RealtimeAgent

    return RealtimeAgent(
        name="Healthcare Voice Agent",
        instructions=f"""{_BASE_INSTRUCTIONS}
You are a healthcare voice assistant. You handle all healthcare operations directly:
- Eligibility: check coverage, copays, deductibles, plan details
- Claims: check status, explain denials, guide submissions
- Prior auth: look up requirements, check status, submit requests
- Pharmacy: check formulary, drug tiers, step therapy, find pharmacies
- Provider directory: find providers, verify network status, NPI lookup
- Medical coding: ICD-10, CPT, HCPCS code lookups

Use your tools to look up information. Keep responses concise for voice.
When information is missing, ask a brief clarifying question.""",
        tools=ALL_TOOLS,
    )
