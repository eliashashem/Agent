from __future__ import annotations

from typing import Dict, Any
from .config import AgentConfig
from .state import AgentState
from .store import SecureStore
from .gmail import GmailClient
from .workflow import execute_workflow


def run_agent(config: AgentConfig) -> Dict[str, Any]:
    state = AgentState.from_config(config)
    store = SecureStore.default()

    # Initialize Gmail client if configured
    provider_name = config.interfaces.provider_api.name.lower()
    if "gmail" in provider_name:
        gmail = GmailClient.from_config(config, store)
    else:
        raise NotImplementedError("Only Gmail API supported in this scaffold")

    report = execute_workflow(config=config, state=state, gmail=gmail, store=store)
    return report
