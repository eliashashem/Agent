from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Dict, List, Optional, Tuple
from .config import AgentConfig
from .store import SecureStore


@dataclass
class GmailMessage:
    id: str
    thread_id: str
    internal_date: int
    snippet: str
    payload: Dict[str, Any]
    label_ids: List[str]


class GmailClient:
    def __init__(self, token: str):
        self.token = token

    @staticmethod
    def from_config(config: AgentConfig, store: SecureStore) -> "GmailClient":
        token = store.read_secret("gmail_token") or ""
        return GmailClient(token=token)

    # Scaffolded methods; real impl would call Google API
    def list_messages(self, query: Optional[str] = None, page_token: Optional[str] = None) -> Dict[str, Any]:
        # Return a shape similar to Gmail API for scaffold
        return {"messages": [], "nextPageToken": None}

    def get_message(self, message_id: str) -> GmailMessage:
        return GmailMessage(
            id=message_id,
            thread_id="",
            internal_date=0,
            snippet="",
            payload={},
            label_ids=[],
        )

    def modify_labels(self, message_id: str, add: List[str], remove: List[str]) -> None:
        return None

    def move_to_label(self, message_id: str, label: str) -> None:
        return None

    def delete_message(self, message_id: str) -> None:
        return None

    def ensure_label(self, name: str) -> str:
        # In Gmail API we'd list/create labels and return its ID.
        return name

    # Helpers for incremental sync scaffolding
    def list_threads_since(self, history_id: Optional[str]) -> Tuple[List[Dict[str, Any]], Optional[str]]:
        # Placeholder: would use Users.history.list in real API
        return [], history_id
