"""Safety guardrails for command execution."""

from __future__ import annotations

from dataclasses import dataclass
import json
import re
from typing import Iterable

from config.settings import (
    AUDIT_LOG_PATH,
    DESTRUCTIVE_KEYWORDS,
    REQUIRE_APPROVAL_FOR_ALL,
    TRUSTED_COMMANDS,
)
from utils.logger import get_logger

logger = get_logger("safety_guardrail", AUDIT_LOG_PATH)


@dataclass(frozen=True)
class CommandRisk:
    """Risk classification for a command."""

    level: str
    reasons: list[str]


def _normalize_command(command: str) -> str:
    return re.sub(r"\s+", " ", command.strip().lower())


def _contains_keywords(command: str, keywords: Iterable[str]) -> list[str]:
    matches: list[str] = []
    for keyword in keywords:
        if keyword in command:
            matches.append(keyword)
    return matches


def analyze_command_risk(command: str) -> str:
    """Return risk level: 'safe', 'moderate', or 'destructive'.

    Args:
        command: Command to analyze.

    Returns:
        Risk level string.
    """
    risk = get_command_risk(command)
    return risk.level


def get_command_risk(command: str) -> CommandRisk:
    """Analyze command risk with reason details."""
    normalized = _normalize_command(command)

    if normalized in TRUSTED_COMMANDS:
        return CommandRisk(level="safe", reasons=["trusted command"])

    destructive = _contains_keywords(normalized, DESTRUCTIVE_KEYWORDS)
    if destructive:
        return CommandRisk(level="destructive", reasons=destructive)

    # Moderate risk heuristics for compound commands.
    if any(op in normalized for op in ["&&", "||", ";", "|"]):
        return CommandRisk(level="moderate", reasons=["compound operator"])

    return CommandRisk(level="safe", reasons=[])


def request_user_approval(command: str, risk_level: str) -> bool:
    """Display warning and request user confirmation.

    Args:
        command: Command to execute.
        risk_level: Risk level computed by guardrails.

    Returns:
        True if approved, False otherwise.
    """
    if REQUIRE_APPROVAL_FOR_ALL:
        prompt = "Approval required for all commands."
    else:
        prompt = f"Risk level: {risk_level.upper()}."

    message = (
        f"{prompt}\n"
        f"Command: {command}\n"
        "Approve execution? (y/N): "
    )
    response = input(message).strip().lower()
    return response in {"y", "yes"}


def log_command_execution(command: str, approved: bool, result: str) -> None:
    """Audit log for all command attempts."""
    record = {
        "command": command,
        "approved": approved,
        "result": result,
    }
    logger.info(json.dumps(record))
