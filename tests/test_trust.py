from app.workflows.trust import tag_trust, TrustLevel


def test_reddit_signal_is_public_unverified():
    assert tag_trust("reddit") == TrustLevel.PUBLIC_UNVERIFIED


def test_youtube_signal_is_public_unverified():
    assert tag_trust("youtube") == TrustLevel.PUBLIC_UNVERIFIED


def test_google_maps_route_is_operational():
    assert tag_trust("google_maps_route") == TrustLevel.OPERATIONAL


def test_public_signal_is_never_governed():
    assert tag_trust("apify_social") not in {TrustLevel.OWNED_GOVERNED, TrustLevel.AUTHORITATIVE}
