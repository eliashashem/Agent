from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Any, List
from .config import AgentConfig


@dataclass
class SummaryItem:
    message_id: str
    sender: str
    subject: str
    date: str
    summary: str


def summarize_important(config: AgentConfig, messages: List[Dict[str, Any]]) -> List[SummaryItem]:
    prefs = config.preferences.summary_preferences
    items: List[SummaryItem] = []
    for msg in messages:
        headers = msg.get("headers", {})
        parts: List[str] = []
        if prefs.include_sender:
            parts.append(headers.get("From", ""))
        if prefs.include_subject:
            parts.append(headers.get("Subject", ""))
        if prefs.include_date:
            parts.append(headers.get("Date", ""))
        if prefs.include_snippet:
            parts.append(msg.get("snippet", ""))
        summary = " • ".join([p for p in parts if p])
        items.append(
            SummaryItem(
                message_id=msg.get("id", ""),
                sender=headers.get("From", ""),
                subject=headers.get("Subject", ""),
                date=headers.get("Date", ""),
                summary=summary,
            )
        )
    return items
