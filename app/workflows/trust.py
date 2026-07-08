from __future__ import annotations

from enum import StrEnum


class TrustLevel(StrEnum):
    PUBLIC_UNVERIFIED = "public_unverified"
    PUBLIC_EXPERIENCE = "public_experience"
    OPERATIONAL = "operational"
    OWNED_GOVERNED = "owned_governed"
    AUTHORITATIVE = "authoritative"


_PUBLIC_UNVERIFIED = {
    "reddit", "youtube", "x", "twitter", "tiktok", "instagram", "apify_social", "apify", "public_forum"
}
_PUBLIC_EXPERIENCE = {"google_review", "tripadvisor_review", "booking_review", "places_review"}
_OPERATIONAL = {"google_maps_route", "weather", "event_calendar", "route_delay", "event_context"}
_OWNED = {"concierge_logs", "crm", "survey", "owned_channel", "partner_feed"}
_AUTHORITATIVE = {"dct_policy", "approved_dct_content", "visit_abudhabi", "tourism_strategy"}


SOURCE_RELIABILITY = {
    TrustLevel.PUBLIC_UNVERIFIED: 0.25,
    TrustLevel.PUBLIC_EXPERIENCE: 0.45,
    TrustLevel.OPERATIONAL: 0.85,
    TrustLevel.OWNED_GOVERNED: 0.95,
    TrustLevel.AUTHORITATIVE: 1.00,
}


def reliability_for_trust(trust: TrustLevel | str) -> float:
    level = trust if isinstance(trust, TrustLevel) else TrustLevel(str(trust))
    return SOURCE_RELIABILITY[level]


def tag_trust(source_type: str) -> TrustLevel:
    normalized = (source_type or "").strip().lower()
    if normalized in _PUBLIC_UNVERIFIED:
        return TrustLevel.PUBLIC_UNVERIFIED
    if normalized in _PUBLIC_EXPERIENCE:
        return TrustLevel.PUBLIC_EXPERIENCE
    if normalized in _OPERATIONAL:
        return TrustLevel.OPERATIONAL
    if normalized in _OWNED:
        return TrustLevel.OWNED_GOVERNED
    if normalized in _AUTHORITATIVE:
        return TrustLevel.AUTHORITATIVE
    return TrustLevel.PUBLIC_UNVERIFIED
