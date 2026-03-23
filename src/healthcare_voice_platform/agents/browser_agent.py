"""Browser agent for navigating payer portals using browser-use.

browser-use is an AI-driven browser automation library that accepts natural
language task descriptions and autonomously navigates web pages using
vision-based analysis. This replaces manual Playwright selector scripting
with LLM-driven navigation that adapts to any payer portal layout.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Optional

from ..errors import BrowserAgentError
from ..settings import Settings

logger = logging.getLogger(__name__)


@dataclass
class BrowserTaskResult:
    success: bool
    task_type: str
    summary: str
    extracted_data: dict = field(default_factory=dict)
    error: Optional[str] = None


async def run_browser_task(
    task_description: str,
    settings: Settings,
    max_steps: int = 20,
) -> BrowserTaskResult:
    """Execute a browser automation task using browser-use.

    The browser-use Agent takes a natural language task description and
    autonomously navigates web pages to complete it — no hardcoded CSS
    selectors needed.

    Args:
        task_description: Plain English description of what to do, e.g.
            "Go to the Aetna provider portal, log in with credentials X,
             navigate to eligibility, and look up member ABC123456"
        settings: Application settings.
        max_steps: Maximum browser navigation steps before stopping.

    Returns:
        BrowserTaskResult with success status and extracted data.
    """
    try:
        from browser_use import Agent as BrowserAgent
        from langchain_openai import ChatOpenAI
    except ImportError:
        raise BrowserAgentError(
            "browser-use is not installed. Run: pip install browser-use"
        )

    try:
        llm = ChatOpenAI(
            model=settings.openai_model,
            api_key=settings.openai_api_key,
        )

        agent = BrowserAgent(
            task=task_description,
            llm=llm,
            max_actions_per_step=5,
        )

        result = await agent.run(max_steps=max_steps)

        extracted_text = ""
        if result and hasattr(result, "final_result"):
            extracted_text = str(result.final_result())
        elif result:
            extracted_text = str(result)

        return BrowserTaskResult(
            success=True,
            task_type="browser_automation",
            summary=f"Task completed: {task_description[:100]}",
            extracted_data={"result": extracted_text},
        )

    except Exception as e:
        logger.error("Browser task failed: %s", e)
        return BrowserTaskResult(
            success=False,
            task_type="browser_automation",
            summary=f"Browser task failed: {task_description[:100]}",
            error=str(e),
        )


async def check_eligibility_via_portal(
    portal_url: str,
    member_id: str,
    payer_name: str,
    settings: Settings,
) -> BrowserTaskResult:
    """Navigate a payer portal to check member eligibility."""
    task = (
        f"Go to {portal_url} for {payer_name}. "
        f"Navigate to the eligibility or member lookup section. "
        f"Search for member ID {member_id}. "
        f"Extract and return the member's eligibility status, plan name, "
        f"copay amounts, deductible information, and any coverage details shown."
    )
    return await run_browser_task(task, settings)


async def check_claim_status_via_portal(
    portal_url: str,
    claim_id: str,
    payer_name: str,
    settings: Settings,
) -> BrowserTaskResult:
    """Navigate a payer portal to check claim status."""
    task = (
        f"Go to {portal_url} for {payer_name}. "
        f"Navigate to the claims or claim status section. "
        f"Search for claim number {claim_id}. "
        f"Extract and return the claim status, payment amounts, denial reason "
        f"if denied, adjudication date, and any action items."
    )
    return await run_browser_task(task, settings)


async def submit_prior_auth_via_portal(
    portal_url: str,
    member_id: str,
    procedure_code: str,
    diagnosis_code: str,
    provider_name: str,
    payer_name: str,
    settings: Settings,
) -> BrowserTaskResult:
    """Navigate a payer portal to submit a prior authorization."""
    task = (
        f"Go to {portal_url} for {payer_name}. "
        f"Navigate to the prior authorization or pre-certification section. "
        f"Start a new prior auth request for member {member_id}. "
        f"Enter procedure code {procedure_code} and diagnosis code {diagnosis_code}. "
        f"Enter requesting provider as {provider_name}. "
        f"Submit the request and extract the confirmation number or reference ID."
    )
    return await run_browser_task(task, settings)


async def download_eob_via_portal(
    portal_url: str,
    claim_id: str,
    payer_name: str,
    settings: Settings,
) -> BrowserTaskResult:
    """Navigate a payer portal to download an Explanation of Benefits."""
    task = (
        f"Go to {portal_url} for {payer_name}. "
        f"Navigate to the claims or EOB section. "
        f"Find claim {claim_id} and download or extract the "
        f"Explanation of Benefits (EOB) details including: "
        f"service dates, billed amount, allowed amount, paid amount, "
        f"patient responsibility, and any adjustment codes."
    )
    return await run_browser_task(task, settings)
