from __future__ import annotations

from dataclasses import dataclass
from typing import List, Dict, Any, Optional
from .config import AgentConfig


@dataclass
class Classification:
    category: str  # one of: ads, promotions, newsletter, important, personal, other
    score: float
    reasons: List[str]


def classify_email(config: AgentConfig, headers: Dict[str, str], snippet: str) -> Classification:
    logic = config.organization_logic.ads_identification
    reasons: List[str] = []
    score = 0.0
    text = (" ".join(headers.values()) + " " + snippet).lower()

    for rule in logic.rules:
        if rule.pattern:
            patterns = rule.pattern if isinstance(rule.pattern, list) else [rule.pattern]
            for pat in patterns:
                if pat.lower() in text:
                    reasons.append(f"pattern:{pat}")
                    score += 0.2
        if rule.domain_blacklist:
            from_addr = headers.get("From", "").lower()
            for dom in rule.domain_blacklist:
                if dom in from_addr:
                    reasons.append(f"blacklist:{dom}")
                    score += 0.3
        if rule.domain_whitelist:
            from_addr = headers.get("From", "").lower()
            for dom in rule.domain_whitelist:
                if dom in from_addr:
                    reasons.append(f"whitelist:{dom}")
                    score -= 0.2

    category = "other"
    if score >= logic.score_threshold:
        category = "ads" if any("advert" in r or "promo" in r or "sale" in r for r in reasons) else "newsletter"

    # Important detection baseline + important senders
    imp = config.organization_logic.important_email_detection
    imp_score = 0.0
    for kw in imp.keywords:
        if kw.lower() in text:
            imp_score += 0.3
    # Honor priority rules for important senders
    for rule in config.preferences.priority_rules:
        if rule.type == "important_sender":
            from_addr = headers.get("From", "").lower()
            for sender in rule.value:
                if sender.lower() in from_addr:
                    imp_score = max(imp_score, 1.0)
                    break
    if imp_score >= imp.sender_reputation_score:
        category = "important"
        reasons.append("important_keywords")

    # Personal heuristic
    if "unsubscribe" not in text and "newsletter" not in text and "advert" not in text and "promo" not in text:
        from_addr = headers.get("From", "").lower()
        if any(c in from_addr for c in ["@gmail.com", "@outlook.com", "@yahoo.com"]) and "noreply" not in from_addr:
            category = "personal"

    return Classification(category=category, score=max(score, imp_score), reasons=reasons)
