from __future__ import annotations


class HealthcareAgentError(Exception):
    """Base exception for the healthcare voice platform."""


class TranscriptionError(HealthcareAgentError):
    """Speech-to-text failure."""


class TtsError(HealthcareAgentError):
    """Text-to-speech failure."""


class AudioError(HealthcareAgentError):
    """Microphone/speaker I/O failure."""


class ToolError(HealthcareAgentError):
    """A LangChain tool raised an operational error."""


class BrowserAgentError(HealthcareAgentError):
    """Browser automation failure."""


class OrchestrationError(HealthcareAgentError):
    """Orchestration-layer failure."""
