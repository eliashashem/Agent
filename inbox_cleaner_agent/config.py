from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import List, Optional, Union, Dict, Any
import json

try:
    import yaml  # type: ignore
except Exception:  # pragma: no cover
    yaml = None  # Fallback if PyYAML is not installed


@dataclass
class SecurityConfig:
    token_storage: str
    min_encrypted_storage: bool
    logs_mask_sensitive_data: bool


@dataclass
class CredentialsConfig:
    oauth_provider: str
    scopes: List[str]
    token_source: str
    token_expiry_handling: str
    security: SecurityConfig


@dataclass
class SummaryPreferences:
    include_sender: bool
    include_subject: bool
    include_snippet: bool
    include_date: bool
    summary_style: str


@dataclass
class PriorityRule:
    type: str
    value: Any
    action: str


@dataclass
class FolderOrganization:
    move_ads_to: str
    subscribe_newsletters_to: str
    archive_old_emails_older_than_days: int
    move_to_archive_on_low_priority: bool


@dataclass
class DeletionPolicy:
    enable_deletion: bool
    delete_ads: bool
    delete_promotions_after_days: int
    permanent_delete: bool
    trash_retention_days: int


@dataclass
class Preferences:
    user_id: str
    primary_email: str
    organization: str
    action_on_ads_subscriptions: str
    summary_preferences: SummaryPreferences
    priority_rules: List[PriorityRule]
    folder_organization: FolderOrganization
    deletion_policy: DeletionPolicy
    dry_run: bool


@dataclass
class AdsIdentificationRule:
    pattern: Optional[Union[str, List[str]]] = None
    category: Optional[str] = None
    domain_whitelist: Optional[List[str]] = None
    domain_blacklist: Optional[List[str]] = None


@dataclass
class AdsIdentificationConfig:
    rules: List[AdsIdentificationRule]
    score_threshold: float


@dataclass
class ImportantEmailDetectionConfig:
    keywords: List[str]
    sender_reputation_score: float


@dataclass
class OrganizationLogic:
    ads_identification: AdsIdentificationConfig
    important_email_detection: ImportantEmailDetectionConfig


@dataclass
class ProviderAPIConfig:
    name: str
    endpoints: List[str]


@dataclass
class InterfacesConfig:
    provider_api: ProviderAPIConfig


@dataclass
class PollingAndSyncConfig:
    poll_interval_minutes: int
    incremental_sync: bool
    last_sync_marker_store: str
    resume_on_failure: bool


@dataclass
class SafetyAndPrivacyConfig:
    confirm_actions_before_deletion: bool
    confirm_actions_before_moving: bool
    log_only: bool
    backup_before_changing: bool
    backup_location: str


@dataclass
class WorkflowStep:
    step: int
    name: str
    description: str
    outcome: Optional[str] = None
    rules: Optional[str] = None
    format: Optional[str] = None
    conditions: Optional[str] = None


@dataclass
class OutputSummaryItem:
    message_id: str
    sender: str
    subject: str
    date: str
    summary: str


@dataclass
class SummaryReport:
    total_processed: int
    ads_moved: int
    emails_deleted: int
    archive_count: int
    important_emails_summaries: List[OutputSummaryItem]


@dataclass
class OutputConfig:
    summary_report: SummaryReport
    next_actions: List[str]


@dataclass
class AgentConfig:
    name: str
    version: str
    description: str
    credentials: CredentialsConfig
    preferences: Preferences
    polling_and_sync: PollingAndSyncConfig
    safety_and_privacy: SafetyAndPrivacyConfig
    organization_logic: OrganizationLogic
    interfaces: InterfacesConfig
    workflow: List[WorkflowStep]
    output: OutputConfig


def _asdict_filtered(obj: Any) -> Dict[str, Any]:
    if hasattr(obj, "__dataclass_fields__"):
        result = {}
        for field_name in obj.__dataclass_fields__:
            value = getattr(obj, field_name)
            result[field_name] = _asdict_filtered(value)
        return result
    if isinstance(obj, list):
        return [_asdict_filtered(v) for v in obj]
    return obj


def _from_dict(cls, data: Dict[str, Any]):
    # Simple recursive factory for nested dataclasses
    field_types = {f.name: f.type for f in cls.__dataclass_fields__.values()}
    kwargs: Dict[str, Any] = {}
    for key, value in data.items():
        f_type = field_types.get(key)
        if f_type is None:
            kwargs[key] = value
            continue
        origin = getattr(f_type, "__origin__", None)
        args = getattr(f_type, "__args__", ())
        if hasattr(f_type, "__dataclass_fields__"):
            kwargs[key] = _from_dict(f_type, value)
        elif origin is list and args:
            inner = args[0]
            if hasattr(inner, "__dataclass_fields__"):
                kwargs[key] = [_from_dict(inner, v) for v in value]
            else:
                kwargs[key] = value
        else:
            kwargs[key] = value
    return cls(**kwargs)  # type: ignore[arg-type]


def load_config(path: Union[str, Path]) -> AgentConfig:
    p = Path(path)
    raw: Dict[str, Any]
    if p.suffix.lower() in {".yaml", ".yml"}:
        if yaml is None:
            raise RuntimeError("PyYAML is not installed. Install it or use JSON config.")
        raw = yaml.safe_load(p.read_text())
    else:
        raw = json.loads(p.read_text())

    return _from_dict(
        AgentConfig,
        raw,
    )


def dump_config(config: AgentConfig) -> Dict[str, Any]:
    return _asdict_filtered(config)
