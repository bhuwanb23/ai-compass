"""Phase 4 API contract tests for evidence-first verdicts and degradation paths."""
from __future__ import annotations

import importlib
import sys
from types import SimpleNamespace

import pytest
from fastapi.testclient import TestClient

from backend.app.main import app
from backend.app.utils import llm_client
from backend.app.utils.arena_client import _dated_probe_dates, _extract_rows, _normalize_rows, _parse_date
from backend.app.utils.privacy_db_loader import find_privacy_match, load_privacy_db
from backend.app.utils.trust_db_loader import find_trust_match, load_trust_db

verdict_route = importlib.import_module("backend.app.routers.verdict")
trending_route = importlib.import_module("backend.app.routers.trending")
main_module = importlib.import_module("backend.app.main")


class StubRust:
    """Deterministic Rust-extension stand-in for HTTP contract tests."""

    @staticmethod
    def score_buzzword_density(_description: str) -> float:
        return 0.73

    @staticmethod
    def detect_pricing_dark_patterns(_pricing_text: str) -> list[str]:
        return ["Trial/renewal wording present (verify terms)"]

    @staticmethod
    def score_permission_anomaly(
        _category: str, _permissions: list[str]
    ) -> tuple[float, list[str]]:
        return 0.25, ["READ_CONTACTS (context-sensitive permission; review necessity)"]


@pytest.fixture()
def client(monkeypatch: pytest.MonkeyPatch):
    monkeypatch.setattr(
        verdict_route,
        "generate_explanation_with_source",
        lambda _data, mode: (f"{mode} fallback explanation", "fallback"),
    )
    with TestClient(app) as test_client:
        test_client.app.state.rust_module = StubRust()
        yield test_client


def test_health_reports_trust_db_entry_count_and_unimplemented_components(client):
    response = client.get("/api/health")

    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "ok"
    assert body["trust_db_entries"] == 33
    assert body["privacy_db_entries"] == 25
    assert body["classifier"] == "not_implemented"
    assert body["wrapper_detector"] == "not_implemented"
    assert body["rust_module"] in {"loaded", "unavailable"}


def test_genie_matches_historical_sophos_record_without_claiming_current_status(client):
    response = client.post("/api/verdict", json={"app_name": "Genie"})

    assert response.status_code == 200
    body = response.json()
    match = body["trust_db_match"]
    assert match["found"] is True
    assert match["match_name"] == "Genie AI Chatbot"
    assert match["match_type"] == "scam"
    assert match["group_type"] == "known_scams"
    assert match["match_score"] > 80
    assert match["risk_status"] == "unknown"
    assert body["overall_assessment"]["value"] == "documented_risk"
    assert "historical" in body["overall_assessment"]["note"].lower()
    assert "current status is unknown" in match["notes"].lower()
    assert body["wrapper_detector"]["status"] == "not_implemented"
    assert body["explanation"]["plain"]["source"] == "fallback"
    assert body["explanation"]["technical"]["source"] == "fallback"


def test_claude_match_is_identity_only_not_a_safety_certification(client):
    response = client.post("/api/verdict", json={"app_name": "Claude"})

    assert response.status_code == 200
    body = response.json()
    match = body["trust_db_match"]
    assert match["found"] is True
    assert match["match_name"] == "Claude"
    assert match["match_type"] == "legit"
    assert match["group_type"] == "known_legit"
    assert match["risk_status"] == "not_assessed"
    assert body["overall_assessment"]["value"] == "documented_legitimate"
    assert body["overall_assessment"]["confidence"] == "identity_match_only"
    assert "not a safety" in body["overall_assessment"]["note"].lower()
    assert "not_assessed" in match["notes"]


def test_unknown_app_with_inputs_returns_independent_rust_signals(client):
    response = client.post(
        "/api/verdict",
        json={
            "app_name": "Unknown Assistant 99273",
            "description": "A revolutionary assistant with a reproducible evaluation.",
            "pricing_text": "Free trial, then weekly subscription.",
            "category": "ai_chat",
            "permissions": ["INTERNET", "READ_CONTACTS"],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["trust_db_match"]["found"] is False
    assert body["overall_assessment"]["value"] == "signals_only"
    assert body["overall_assessment"]["signals_computed"] == 3
    assert body["overall_assessment"]["signals_missing"] == 0

    signals = body["rust_signals"]
    assert signals["buzzword_density"] == {
        "value": 0.73,
        "value_type": "bounded_lexical_heuristic_not_probability",
        "status": "computed",
        "input_used": "description_text",
        "input_provenance": {
            "source": "user_request",
            "fields": ["description_text"],
        },
    }
    assert signals["pricing_dark_patterns"]["review_prompt_count"] == 1
    assert signals["pricing_dark_patterns"]["status"] == "computed"
    assert signals["pricing_dark_patterns"]["input_used"] == "pricing_text"
    assert signals["permission_anomaly"]["value"] == 0.25
    assert signals["permission_anomaly"]["status"] == "computed"
    assert signals["permission_anomaly"]["input_used"] == "permissions"
    assert signals["permission_anomaly"]["value_type"] == (
        "flagged_unique_permission_ratio_not_probability"
    )
    assert signals["permission_anomaly"]["input_provenance"] == {
        "source": "user_request",
        "fields": ["app_category", "permissions"],
    }
    assert "Apple App Privacy" in signals["permission_anomaly"]["method_note"]
    assert body["classifier"]["status"] == "not_implemented"
    assert body["wrapper_detector"]["status"] == "not_implemented"


def test_real_rust_extension_runs_through_verdict_route(client):
    compass_core = pytest.importorskip("compass_core")
    client.app.state.rust_module = compass_core
    response = client.post(
        "/api/verdict",
        json={
            "app_name": "An Unmatched Product 9842",
            "description_text": "A revolutionary tool with benchmark data.",
            "pricing_text": "$4.99 billed weekly after a free trial.",
            "app_category": "ai_chat",
            "permissions": ["INTERNET", "READ_CONTACTS"],
        },
    )

    assert response.status_code == 200
    body = response.json()
    assert body["trust_db_match"]["found"] is False
    assert body["overall_assessment"]["value"] == "signals_only"
    assert all(signal["status"] == "computed" for signal in body["rust_signals"].values())
    assert body["rust_signals"]["pricing_dark_patterns"]["review_prompt_count"] > 0
    assert body["rust_signals"]["permission_anomaly"]["value"] > 0


def test_missing_optional_inputs_are_explicit_and_not_treated_as_zeroes(client):
    response = client.post("/api/verdict", json={"app_name": "Unlisted Widget 9385"})

    assert response.status_code == 200
    body = response.json()
    assert body["trust_db_match"]["found"] is False
    assert body["overall_assessment"]["value"] == "insufficient_evidence"
    assert body["overall_assessment"]["signals_computed"] == 0
    assert body["overall_assessment"]["signals_missing"] == 3
    assert {signal["status"] for signal in body["rust_signals"].values()} == {
        "insufficient_input"
    }
    assert all(signal["input_used"] is None for signal in body["rust_signals"].values())
    assert all(
        signal["input_provenance"]["source"] == "not_supplied"
        for signal in body["rust_signals"].values()
    )


def test_rust_unavailability_degrades_to_trust_db_only(client):
    client.app.state.rust_module = None
    response = client.post(
        "/api/verdict",
        json={"app_name": "Claude", "description": "A description is supplied."},
    )

    assert response.status_code == 200
    body = response.json()
    assert body["trust_db_match"]["found"] is True
    assert body["overall_assessment"]["value"] == "documented_legitimate"
    assert body["rust_signals"]["buzzword_density"]["status"] == "unavailable"
    assert body["rust_signals"]["buzzword_density"]["input_used"] == "description_text"
    assert body["rust_signals"]["pricing_dark_patterns"]["status"] == "insufficient_input"
    assert body["overall_assessment"]["signals_computed"] == 0
    assert body["overall_assessment"]["signals_missing"] == 3


def test_compare_is_two_or_three_independent_trust_db_lookups_only(client):
    response = client.post("/api/compare", json={"tools": ["Genie", "Claude"]})

    assert response.status_code == 200
    body = response.json()
    assert [row["query"] for row in body["results"]] == ["Genie", "Claude"]
    assert [row["trust_db_match"]["match_type"] for row in body["results"]] == [
        "scam",
        "legit",
    ]
    assert "only" in body["scope"].lower()
    assert client.post("/api/compare", json={"app_names": ["Claude"]}).status_code == 422
    assert (
        client.post(
            "/api/compare",
            json={"app_names": ["Claude", "Genie", "ChatGPT", "Gemini"]},
        ).status_code
        == 422
    )


def test_trending_returns_documented_risks_when_arena_is_unavailable(
    client, monkeypatch: pytest.MonkeyPatch
):
    async def fail_upstream(_limit: int = 10):
        raise RuntimeError("upstream unavailable")

    monkeypatch.setattr(trending_route, "fetch_top_text_models_with_status", fail_upstream)
    response = client.get("/api/trending")

    assert response.status_code == 200
    body = response.json()
    assert body["top_models"] == []
    assert body["top_models_status"] == "unavailable_or_empty"
    assert len(body["documented_risks"]) == 8
    assert all(item["risk_status"] == "unknown" for item in body["documented_risks"])


def test_trending_parses_arena_rows_without_inventing_rank_or_data():
    payload = {
        "leaderboards": {
            "text": [
                {"rank": 2, "model": "Model B", "score": 1200},
                {"rank": 1, "model": "Model A", "score": 1250},
                {"model": "Model C", "score": 1170},
            ],
            "vision": [{"rank": 1, "model": "Vision-only", "score": 2000}],
        }
    }

    rows = _extract_rows(payload)
    normalized = _normalize_rows(rows or [], limit=2)
    assert [row["model"] for row in normalized] == ["Model A", "Model B"]
    assert [row["rank"] for row in normalized] == [1, 2]
    assert _extract_rows({"updated_at": "2026-12-01", "leaderboards": {}}) is None


def test_arena_normalize_keeps_vendor_as_provider():
    rows = [
        {"rank": 1, "model": "m1", "score": 1500, "vendor": "Anthropic"},
        {"rank": 2, "model": "m2", "score": 1490, "provider": "OpenAI"},
    ]
    normalized = _normalize_rows(rows, limit=10)
    assert normalized[0]["provider"] == "Anthropic"
    assert normalized[1]["provider"] == "OpenAI"


def test_arena_dated_probe_dates_step_weekly_backwards():
    import datetime

    probes = _dated_probe_dates(datetime.date(2026, 12, 10))
    assert probes[0] == datetime.date(2026, 12, 10)
    assert probes[1] == datetime.date(2026, 12, 3)
    assert datetime.date(2026, 10, 1) in [
        datetime.date(2026, 12, 10) - datetime.timedelta(days=7 * w) for w in range(13)
    ]
    assert len(probes) == 13
    assert _parse_date("2026-12-10T15:56:47Z") == datetime.date(2026, 12, 10)
    assert _parse_date("not-a-date") is None
    assert _parse_date(None) is None


def test_verdict_and_compare_validation_errors_are_422(client):
    assert client.post("/api/verdict", json={"app_name": "   "}).status_code == 422
    assert client.post(
        "/api/compare", json={"app_names": ["Claude", "Claude"]}
    ).status_code == 422


def test_trust_db_loader_matches_aliases_and_uses_strict_80_point_cutoff():
    trust_db = load_trust_db()

    alias_match = find_trust_match("Chatbot AI Assistant - Genie", trust_db)
    assert alias_match is not None
    assert alias_match["match_type"] == "scam"
    assert alias_match["group_type"] == "known_scams"
    assert alias_match["match_score"] == 100

    # RapidFuzz WRatio gives this pair exactly 80. With a strict >80 cutoff it
    # must not associate ChatGPT with the unrelated historical "Chat GBT" app.
    isolated_db = {"known_scams": [{"app_name": "Chat GBT"}], "known_legit": []}
    assert find_trust_match("ChatGPT", isolated_db) is None
    assert find_trust_match("NoSuch Chatbot 734", trust_db) is None
    assert find_trust_match("Unknown Assistant 99273", trust_db) is None
    assert find_trust_match("ChatGenie Pro", trust_db) is None


def test_missing_trust_db_fails_application_startup(monkeypatch: pytest.MonkeyPatch):
    def missing_database():
        raise FileNotFoundError("fixture: Trust DB missing")

    monkeypatch.setattr(main_module, "load_trust_db", missing_database)
    with pytest.raises(RuntimeError, match="cannot start"):
        with TestClient(app):
            pass


def test_gemini_explanation_falls_back_per_call(monkeypatch: pytest.MonkeyPatch):
    class FakeModels:
        def generate_content(self, model=None, contents="", config=None, **_kwargs):
            if "Mode: technical" in contents:
                raise RuntimeError("simulated provider failure")
            return SimpleNamespace(text="A cautious explanation based on supplied evidence.")

    class FakeClient:
        def __init__(self, api_key=None, **_kwargs):
            assert api_key == "configured-test-key"
            self.models = FakeModels()

    fake_types = SimpleNamespace(
        GenerateContentConfig=lambda **kwargs: SimpleNamespace(**kwargs),
        HttpOptions=lambda **kwargs: SimpleNamespace(**kwargs),
    )
    fake_genai = SimpleNamespace(Client=FakeClient, types=fake_types)
    monkeypatch.setattr(llm_client.settings, "gemini_api_key", "configured-test-key")
    # Fake the parent packages too: `from google import genai` and
    # `from google.genai import types` resolve through the parent package
    # attributes, so replacing only the leaf sys.modules entries is not
    # enough when the real SDK shape differs.
    fake_google = SimpleNamespace(genai=fake_genai)
    fake_google_genai_package = SimpleNamespace(types=fake_types, Client=FakeClient)
    monkeypatch.setitem(sys.modules, "google", fake_google)
    monkeypatch.setitem(sys.modules, "google.genai", fake_google_genai_package)
    monkeypatch.setitem(sys.modules, "google.genai.types", fake_types)

    context = {
        "trust_db_match": {"found": False, "evidence_sources": []},
        "rust_signals": {},
        "overall_assessment": {"value": "insufficient_evidence"},
    }
    plain_text, plain_source = llm_client.generate_explanation_with_source(context, "plain")
    technical_text, technical_source = llm_client.generate_explanation_with_source(
        context, "technical"
    )

    assert plain_source == "llm"
    assert plain_text.startswith("A cautious")
    assert technical_source == "fallback"
    assert "insufficient_evidence" in technical_text


def test_verdict_includes_privacy_profile_for_known_product(client):
    response = client.post("/api/verdict", json={"app_name": "Claude"})

    assert response.status_code == 200
    profile = response.json()["privacy_profile"]
    assert profile["found"] is True
    assert profile["match_name"] == "Claude"
    assert profile["match_score"] > 80
    assert profile["record_id"] == "anthropic-claude-consumer"
    assert profile["training_use"]["status"] == "conditional"
    assert "opt" in profile["training_use"]["summary"].lower()
    assert profile["retention"]["status"]
    assert profile["source_url"].startswith("https://")
    assert profile["controls"]


def test_verdict_privacy_profile_empty_for_unknown_and_scam_names(client):
    for name in ("Genie", "Unlisted Widget 9385"):
        response = client.post("/api/verdict", json={"app_name": name})
        profile = response.json()["privacy_profile"]
        assert profile["found"] is False
        assert profile["match_name"] is None
        assert profile["training_use"] is None
        assert profile["controls"] == []


def test_compare_includes_per_tool_privacy_profiles(client):
    response = client.post("/api/compare", json={"tools": ["Genie", "ChatGPT"]})

    assert response.status_code == 200
    rows = response.json()["results"]
    assert rows[0]["privacy_profile"]["found"] is False
    assert rows[1]["privacy_profile"]["found"] is True
    assert rows[1]["privacy_profile"]["match_name"] == "ChatGPT"


def test_privacy_loader_matches_aliases_and_strict_cutoff():
    privacy_db = load_privacy_db()

    alias_match = find_privacy_match("Le Chat", privacy_db)
    assert alias_match is not None
    assert alias_match["match_name"].startswith("Mistral Vibe")
    assert alias_match["match_score"] > 80

    isolated_db = {"profiles": [{"product_name": "Chat GBT"}]}
    # WRatio for this pair is exactly 80; strict >80 must not associate them.
    assert find_privacy_match("ChatGPT", isolated_db) is None
    assert find_privacy_match("NoSuch Product 734", privacy_db) is None
    assert find_privacy_match("   ", privacy_db) is None
