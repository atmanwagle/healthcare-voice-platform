"""Orchestration layer using the OpenAI Agents SDK.

Uses Runner for text-based interactions and RealtimeRunner for voice.
The triage agent handles routing via handoffs — no manual dispatch needed.
Browser tasks are invoked when API tools aren't sufficient.
"""

from __future__ import annotations

import asyncio
import logging
from dataclasses import dataclass, field
from typing import Any, Optional

from agents import Runner
from agents.result import RunResult

from ..settings import Settings, load_settings
from ..errors import OrchestrationError
from .voice_agent import build_triage_agent, build_realtime_triage_agent
from .browser_agent import (
    BrowserTaskResult,
    run_browser_task,
    check_eligibility_via_portal,
    check_claim_status_via_portal,
    submit_prior_auth_via_portal,
)

logger = logging.getLogger(__name__)


@dataclass
class WorkflowStep:
    description: str
    channel: str  # "agent", "browser"
    status: str = "pending"
    result: Optional[str] = None
    error: Optional[str] = None


@dataclass
class Workflow:
    name: str
    steps: list[WorkflowStep] = field(default_factory=list)
    status: str = "pending"
    context: dict[str, Any] = field(default_factory=dict)


class Orchestrator:
    """Central coordinator for the healthcare voice platform.

    Text mode uses Runner.run_sync() with the triage agent (which routes
    to specialists via handoffs). Voice mode uses RealtimeRunner for
    sub-second speech-to-speech. Browser tasks use browser-use.

    Usage:
        orchestrator = Orchestrator()
        response = orchestrator.run_text("Check eligibility for ABC123456")
        response = await orchestrator.run_text_async("Check claim CLM-2025-002")
    """

    def __init__(self, settings: Optional[Settings] = None) -> None:
        self._settings = settings or load_settings()
        self._triage_agent = build_triage_agent(self._settings.openai_model)
        self._input_items: list = []

    def run_text(self, user_message: str) -> str:
        """Synchronous text interaction via the triage agent with handoffs.

        Maintains conversation history across turns so follow-up questions
        and multi-turn handoffs work correctly.
        """
        self._input_items.append({"role": "user", "content": user_message})
        try:
            result: RunResult = Runner.run_sync(
                self._triage_agent,
                input=self._input_items,
            )
            self._input_items = result.to_input_list()
            return result.final_output
        except Exception as e:
            logger.error("Agent error: %s", e)
            raise OrchestrationError(f"Agent failed: {e}")

    async def run_text_async(self, user_message: str) -> str:
        """Async text interaction via the triage agent with handoffs.

        Maintains conversation history across turns so follow-up questions
        and multi-turn handoffs work correctly.
        """
        self._input_items.append({"role": "user", "content": user_message})
        try:
            result: RunResult = await Runner.run(
                self._triage_agent,
                input=self._input_items,
            )
            self._input_items = result.to_input_list()
            return result.final_output
        except Exception as e:
            logger.error("Agent error: %s", e)
            raise OrchestrationError(f"Agent failed: {e}")

    async def run_text_streamed(self, user_message: str):
        """Streaming text interaction — yields events as they arrive."""
        try:
            result = Runner.run_streamed(
                self._triage_agent,
                input=user_message,
            )
            async for event in result.stream_events():
                yield event
        except Exception as e:
            logger.error("Streaming error: %s", e)
            raise OrchestrationError(f"Streaming failed: {e}")

    def build_realtime_session(self):
        """Create a RealtimeRunner for voice mode.

        Returns (runner, agent) — caller manages the session lifecycle.
        """
        from agents.realtime import RealtimeRunner

        agent = build_realtime_triage_agent(self._settings.openai_model)

        runner = RealtimeRunner(
            starting_agent=agent,
            config={
                "model_settings": {
                    "model_name": self._settings.openai_realtime_model,
                    "audio": {
                        "input": {
                            "format": "pcm16",
                            "transcription": {"model": "gpt-4o-mini-transcribe"},
                            "turn_detection": {
                                "type": "semantic_vad",
                                "interrupt_response": True,
                            },
                        },
                        "output": {
                            "format": "pcm16",
                            "voice": self._settings.voice,
                        },
                    },
                },
            },
        )

        return runner, agent

    async def run_browser_task(self, task_description: str) -> BrowserTaskResult:
        """Run an arbitrary browser automation task."""
        return await run_browser_task(task_description, self._settings)

    async def run_workflow(self, workflow: Workflow) -> Workflow:
        """Execute a multi-step workflow, routing each step appropriately."""
        workflow.status = "running"
        logger.info("Starting workflow: %s (%d steps)", workflow.name, len(workflow.steps))

        for i, step in enumerate(workflow.steps):
            step.status = "running"
            logger.info("Step %d/%d: %s [%s]", i + 1, len(workflow.steps), step.description, step.channel)

            try:
                if step.channel == "agent":
                    result = await self.run_text_async(step.description)
                    step.result = result
                elif step.channel == "browser":
                    browser_result = await run_browser_task(
                        step.description, self._settings
                    )
                    step.result = browser_result.summary
                    if not browser_result.success:
                        step.status = "failed"
                        step.error = browser_result.error
                        continue
                else:
                    step.status = "failed"
                    step.error = f"Unknown channel: {step.channel}"
                    continue

                step.status = "completed"

            except Exception as e:
                step.status = "failed"
                step.error = str(e)
                logger.error("Step %d failed: %s", i + 1, e)

        completed = sum(1 for s in workflow.steps if s.status == "completed")
        workflow.status = "completed" if completed == len(workflow.steps) else "partial"
        logger.info("Workflow '%s': %d/%d steps completed", workflow.name, completed, len(workflow.steps))
        return workflow

    @staticmethod
    def build_denial_resolution_workflow(claim_id: str) -> Workflow:
        """Pre-built workflow for resolving a denied claim."""
        return Workflow(
            name=f"Denial Resolution — {claim_id}",
            steps=[
                WorkflowStep(
                    description=f"Check the status of claim {claim_id} and identify the denial reason.",
                    channel="agent",
                ),
                WorkflowStep(
                    description=f"Based on the denial for claim {claim_id}, look up prior auth requirements for the denied procedure and the patient's payer.",
                    channel="agent",
                ),
                WorkflowStep(
                    description=f"Summarize all findings and provide a step-by-step action plan for resolving denied claim {claim_id}, including appeal options.",
                    channel="agent",
                ),
            ],
            context={"claim_id": claim_id},
        )

    @staticmethod
    def build_new_patient_onboarding_workflow(member_id: str, payer_name: str) -> Workflow:
        """Pre-built workflow for onboarding a new patient."""
        return Workflow(
            name=f"New Patient Onboarding — {member_id}",
            steps=[
                WorkflowStep(
                    description=f"Check eligibility and benefits for member {member_id}.",
                    channel="agent",
                ),
                WorkflowStep(
                    description=f"Check pharmacy benefits for member {member_id}.",
                    channel="agent",
                ),
                WorkflowStep(
                    description=f"Find in-network primary care providers for {payer_name} that are accepting new patients.",
                    channel="agent",
                ),
                WorkflowStep(
                    description=f"Summarize all onboarding information for member {member_id}: coverage details, pharmacy benefits, and recommended providers.",
                    channel="agent",
                ),
            ],
            context={"member_id": member_id, "payer_name": payer_name},
        )
