from __future__ import annotations

from dataclasses import dataclass
from typing import Optional
from .config import AgentConfig
from .store import SecureStore


@dataclass
class AgentState:
    last_sync_marker: Optional[str]

    @staticmethod
    def from_config(config: AgentConfig) -> "AgentState":
        store = SecureStore.default()
        marker = store.read_secret("last_sync_marker")
        return AgentState(last_sync_marker=marker)

    def persist(self) -> None:
        store = SecureStore.default()
        if self.last_sync_marker:
            store.write_secret("last_sync_marker", self.last_sync_marker)
