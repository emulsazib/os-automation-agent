"""Terminal command execution tool with safety guardrails."""

from __future__ import annotations

import subprocess
from typing import Optional

from colorama import Fore, Style
from langchain.tools import tool

from config.settings import COMMAND_TIMEOUT, REQUIRE_APPROVAL_FOR_ALL
from utils.logger import get_logger
from utils.safety_guardrail import (
    analyze_command_risk,
    log_command_execution,
    request_user_approval,
)

logger = get_logger("terminal_tool")


def _format_output(output: str, is_error: bool = False) -> str:
    color = Fore.RED if is_error else Fore.GREEN
    return f"{color}{output}{Style.RESET_ALL}"


@tool
def run_terminal_command(command: str, timeout: Optional[int] = None) -> str:
    """Execute terminal commands with safety checks.

    Args:
        command: Shell command to execute.
        timeout: Optional timeout override in seconds.

    Returns:
        Command output or error message.
    """
    if not command.strip():
        return _format_output("No command provided.", is_error=True)

    risk_level = analyze_command_risk(command)
    requires_approval = REQUIRE_APPROVAL_FOR_ALL or risk_level in {"moderate", "destructive"}

    approved = True
    if requires_approval:
        approved = request_user_approval(command, risk_level)
        if not approved:
            log_command_execution(command, approved=False, result="denied")
            return _format_output("Command cancelled by user.", is_error=True)

    try:
        result = subprocess.run(
            command,
            shell=True,
            check=False,
            capture_output=True,
            text=True,
            timeout=timeout or COMMAND_TIMEOUT,
        )
        stdout = result.stdout.strip()
        stderr = result.stderr.strip()
        if result.returncode == 0:
            log_command_execution(command, approved=True, result="success")
            return _format_output(stdout or "Command completed successfully.")

        log_command_execution(command, approved=True, result="error")
        return _format_output(stderr or "Command failed.", is_error=True)
    except subprocess.TimeoutExpired:
        log_command_execution(command, approved=True, result="timeout")
        return _format_output("Command timed out.", is_error=True)
    except Exception as exc:  # pragma: no cover - defensive
        logger.exception("Command execution failed: %s", exc)
        log_command_execution(command, approved=True, result="exception")
        return _format_output(f"Error: {exc}", is_error=True)
