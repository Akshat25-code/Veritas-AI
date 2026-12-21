import pytest
from pathlib import Path
from agents.council_5agents import Mode2SeriousCouncilOrchestrator
from utils.baas_client import TattvyaBaaSClient, UserProfile

def test_mode2_serious_council_investigation():
    orch = Mode2SeriousCouncilOrchestrator(provider="openai", api_key="mock_offline_key", model="gpt-4o")
    report = orch.run_investigation("Bhagavad Gita 2.47 on selfless action")

    assert report["mode"] == "SERIOUS_MODE_5_AGENTS"
    assert "truth_score" in report
    assert "confidence" in report
    assert "consensus_matrix" in report
    assert len(report["consensus_matrix"]) == 4  # 4 investigating agents + 1 judge synthesizer
    assert len(report["primary_sources"]) >= 1
    assert "linguistic_audit" in report
    assert "historical_context" in report
    assert "myth_debunking" in report

def test_baas_guest_and_google_sessions(tmp_path):
    test_db = tmp_path / "test_baas.db"
    baas = TattvyaBaaSClient(db_path=test_db)

    # 1. Test Guest Session
    guest = baas.create_guest_session()
    assert guest.uid.startswith("guest_")
    assert guest.is_authenticated is False
    assert guest.tier == "Guest Explorer"

    # 2. Test Google Auth Session
    user = baas.authenticate_google_user(
        google_id="10928374",
        email="researcher@google.com",
        name="Dr. Aryan Sharma"
    )
    assert user.uid == "google_10928374"
    assert user.is_authenticated is True
    assert user.email == "researcher@google.com"

    # 3. Retrieve Profile
    fetched = baas.get_user_profile("google_10928374")
    assert fetched is not None
    assert fetched.display_name == "Dr. Aryan Sharma"

def test_baas_dossier_library_and_sharing(tmp_path):
    test_db = tmp_path / "test_baas.db"
    baas = TattvyaBaaSClient(db_path=test_db)
    user = baas.authenticate_google_user("123", "test@test.com", "Test User")

    # 1. Save Dossier
    dos_id = baas.save_dossier(
        uid=user.uid,
        claim="Gita 2.47 Nishkama Karma",
        mode="SERIOUS",
        truth_score=98.5,
        verdict="VERIFIED_CANONICAL_TRUE",
        data={"summary": "Accurately represents verse 2.47."},
        tag="Dharma & Culture"
    )
    assert dos_id.startswith("dos_")

    # 2. List & Filter
    dossiers = baas.list_user_dossiers(uid=user.uid, tag="Dharma & Culture")
    assert len(dossiers) == 1
    assert dossiers[0]["claim"] == "Gita 2.47 Nishkama Karma"
    assert dossiers[0]["truth_score"] == 98.5

    # 3. Search Query
    search_hits = baas.list_user_dossiers(uid=user.uid, search_query="Nishkama")
    assert len(search_hits) == 1

    # 4. Public Link & Embed Badge
    share_url = baas.make_dossier_public(dos_id)
    assert f"/share/{dos_id}" in share_url

    badge = baas.generate_embed_badge(98.5, "VERIFIED")
    assert "98%" in badge or "99%" in badge
    assert "#10B981" in badge
