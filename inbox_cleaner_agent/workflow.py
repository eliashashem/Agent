from __future__ import annotations

from typing import Dict, Any, List, Optional
from .config import AgentConfig
from .state import AgentState
from .gmail import GmailClient
from .classifier import classify_email
from .summarizer import summarize_important
from pathlib import Path
import json
import os


def execute_workflow(config: AgentConfig, state: AgentState, gmail: GmailClient, store) -> Dict[str, Any]:
    # Step 1: authenticate (assumed via token in store for scaffold)
    token_present = bool(gmail.token)

    # Step 2: sync inbox (scaffold incremental)
    messages: List[Dict[str, Any]] = []
    next_marker: Optional[str] = state.last_sync_marker
    batch, next_marker = gmail.list_threads_since(state.last_sync_marker)
    # Convert threads to messages in scaffold (no-op)
    for _ in batch:
        pass

    # Step 3: classify
    classified: List[Dict[str, Any]] = []
    for msg in messages:
        headers = msg.get("headers", {})
        cl = classify_email(config, headers=headers, snippet=msg.get("snippet", ""))
        classified.append({"message": msg, "classification": cl})

    # Step 4: summarize important
    important_msgs = [c["message"] for c in classified if c["classification"].category == "important"]
    summaries = summarize_important(config, important_msgs)

    # Steps 5-6: actions and organization (dry_run-only, backup)
    prefs = config.preferences
    safety = config.safety_and_privacy
    ads_moved = 0
    emails_deleted = 0
    archive_count = 0
    backup_dir = Path(os.environ.get("INBOX_AGENT_BACKUP_DIR", "/workspace/.inbox_agent_backup"))
    if safety.backup_before_changing:
        backup_dir.mkdir(parents=True, exist_ok=True)

    for item in classified:
        msg = item["message"]
        cl = item["classification"]
        if cl.category in ("ads", "newsletter"):
            if prefs.deletion_policy.enable_deletion and prefs.deletion_policy.delete_ads:
                if prefs.dry_run or safety.confirm_actions_before_deletion:
                    emails_deleted += 1
                    # backup scaffold
                    (backup_dir / f"delete_{msg.get('id','unknown')}.json").write_text(json.dumps(msg))
                else:
                    emails_deleted += 1
                    # gmail.delete_message(msg['id'])
            else:
                target = (
                    prefs.folder_organization.move_ads_to
                    if cl.category == "ads"
                    else prefs.folder_organization.subscribe_newsletters_to
                )
                if prefs.dry_run or safety.confirm_actions_before_moving:
                    ads_moved += 1
                    (backup_dir / f"move_{msg.get('id','unknown')}.json").write_text(json.dumps({"to": target, "msg": msg}))
                else:
                    ads_moved += 1
                    # label_id = gmail.ensure_label(target)
                    # gmail.move_to_label(msg['id'], label_id)

    # Step 7: report
    report = {
        "summary_report": {
            "total_processed": len(messages),
            "ads_moved": ads_moved,
            "emails_deleted": emails_deleted,
            "archive_count": archive_count,
            "important_emails_summaries": [s.__dict__ for s in summaries],
        },
        "next_actions": [
            "Review dry_run results and adjust rules",
            "Disable deletion on real run until confirmed",
            "Enable two-factor authentication on email provider",
        ],
        "authenticated": token_present,
        "next_sync_marker": next_marker,
    }
    return report
