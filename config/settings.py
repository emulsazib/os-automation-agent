"""Application configuration settings."""

from __future__ import annotations

import os
from dotenv import load_dotenv

load_dotenv()

# LLM Configuration
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "openai")
LLM_MODEL = os.getenv("LLM_MODEL", "gpt-4")
LLM_TEMPERATURE = float(os.getenv("LLM_TEMPERATURE", "0"))

# Safety Configuration
COMMAND_TIMEOUT = int(os.getenv("COMMAND_TIMEOUT", "10"))
REQUIRE_APPROVAL_FOR_ALL = os.getenv("REQUIRE_APPROVAL_FOR_ALL", "false").lower() == "true"
TRUSTED_COMMANDS = {
    cmd.strip() for cmd in os.getenv("TRUSTED_COMMANDS", "").split(",") if cmd.strip()
}

# Scanning Configuration
MALWARE_DB_PATH = os.getenv("MALWARE_DB_PATH", "./data/malware_signatures.json")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
AUDIT_LOG_PATH = os.getenv("AUDIT_LOG_PATH", "./logs/command_audit.log")

# Destructive Keywords
DESTRUCTIVE_KEYWORDS = [
    "rm",
    "mv",
    "cp",
    "chmod",
    "chown",
    "touch",
    ">",
    ">>",
    "dd",
    "wget",
    "curl",
    "sudo",
    "python",
    "sh",
    "bash",
    "exec",
    "eval",
]
