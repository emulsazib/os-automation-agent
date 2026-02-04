"""Main OS Automation Agent with LLM integration."""

from __future__ import annotations

import os
from typing import Optional

from dotenv import load_dotenv
try:  # langchain<0.2
    from langchain.agents import AgentType, initialize_agent
except ImportError:  # langchain>=0.2
    AgentType = None
    initialize_agent = None
    from langchain.agents import AgentExecutor, create_structured_chat_agent
    from langchain.prompts import ChatPromptTemplate, MessagesPlaceholder
    try:
        from langchain.agents import create_openai_tools_agent
    except ImportError:
        from langchain.agents import create_openai_functions_agent as create_openai_tools_agent
from langchain.memory import ConversationBufferMemory

from config import settings
from tools.file_integrity_checker import check_file_integrity
from tools.malware_scanner import scan_for_malware
from tools.terminal_tool import run_terminal_command
from utils.logger import get_logger

load_dotenv()

logger = get_logger("os_agent")


def _get_llm(provider: str, model: Optional[str]):
    provider = provider.lower()
    if provider == "openai":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(
            model=model or settings.LLM_MODEL,
            temperature=settings.LLM_TEMPERATURE,
            openai_api_key=settings.OPENAI_API_KEY,
        )
    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(
            model=model or "claude-3-5-sonnet-20241022",
            temperature=settings.LLM_TEMPERATURE,
            anthropic_api_key=settings.ANTHROPIC_API_KEY,
            max_tokens=4096,
        )
    if provider == "ollama":
        from langchain_community.llms import Ollama

        return Ollama(
            model=model or "llama2",
            temperature=settings.LLM_TEMPERATURE,
            base_url=os.getenv("OLLAMA_URL", "http://localhost:11434"),
        )

    raise ValueError(f"Unknown provider: {provider}")


def create_agent(provider: Optional[str] = None, model: Optional[str] = None):
    """Create and configure the LangChain agent."""
    provider = provider or settings.LLM_PROVIDER
    llm = _get_llm(provider, model)

    tools = [
        run_terminal_command,
        scan_for_malware,
        check_file_integrity,
    ]

    memory = ConversationBufferMemory(
        memory_key="chat_history",
        return_messages=True,
    )

    system_message = """You are a secure OS automation assistant. Your capabilities:
1. Execute terminal commands (with user approval for destructive actions)
2. Scan for malware using hash signatures
3. Check file integrity and detect corruption

SAFETY RULES:
- Always explain what you're about to do before executing commands
- Never bypass the safety guardrail
- Recommend safe alternatives when possible
- Be transparent about risks
"""

    if initialize_agent:
        agent_type = (
            AgentType.OPENAI_FUNCTIONS
            if provider == "openai"
            else AgentType.STRUCTURED_CHAT_ZERO_SHOT_REACT_DESCRIPTION
        )
        agent = initialize_agent(
            tools=tools,
            llm=llm,
            agent=agent_type,
            verbose=True,
            memory=memory,
            max_iterations=5,
            early_stopping_method="generate",
            handle_parsing_errors=True,
            agent_kwargs={"system_message": system_message},
        )
    else:
        prompt = ChatPromptTemplate.from_messages(
            [
                ("system", system_message),
                MessagesPlaceholder(variable_name="chat_history"),
                ("user", "{input}"),
                MessagesPlaceholder(variable_name="agent_scratchpad"),
            ]
        )
        if provider == "openai":
            agent_core = create_openai_tools_agent(llm=llm, tools=tools, prompt=prompt)
        else:
            agent_core = create_structured_chat_agent(llm=llm, tools=tools, prompt=prompt)
        agent = AgentExecutor(
            agent=agent_core,
            tools=tools,
            verbose=True,
            memory=memory,
            max_iterations=5,
            handle_parsing_errors=True,
        )

    logger.info("Agent initialized with provider=%s", provider)
    return agent
