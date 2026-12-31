"""Fail-closed publication policy gates."""
from dataclasses import dataclass

@dataclass(frozen=True)
class PublicationDecision:
    allowed: bool
    reasons: tuple[str, ...]


def evaluate_publication(*, rights_verified: bool, rights_cover_destination: bool,
                         clip_approved: bool, platform_authorized: bool,
                         public_publishing_enabled: bool) -> PublicationDecision:
    """Return an explicit decision; missing/false evidence always blocks posting."""
    checks = {
        "source rights are not verified": rights_verified,
        "rights do not cover this destination": rights_cover_destination,
        "clip has not received human approval": clip_approved,
        "platform account is not authorized": platform_authorized,
        "public publishing is disabled by policy": public_publishing_enabled,
    }
    reasons = tuple(message for message, passed in checks.items() if not passed)
    return PublicationDecision(allowed=not reasons, reasons=reasons)
