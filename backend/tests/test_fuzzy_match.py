"""Unit tests for the shared fuzzy-match util used by both DB loaders."""
from backend.app.utils.fuzzy_match import (
    best_fuzzy_match,
    candidate_names,
    has_informative_token_overlap,
    informative_name_tokens,
)


def test_informative_tokens_strip_generic_category_words():
    assert informative_name_tokens("Unknown Assistant 99273") == {"unknown"}
    assert informative_name_tokens("AI Chat Pro") == {"pro"}


def test_generic_word_alone_is_not_an_overlap():
    assert has_informative_token_overlap("Unknown Assistant", "GAI Assistant") is False
    assert has_informative_token_overlap("Genie", "Genie AI Chatbot") is True


def test_one_character_typo_in_distinctive_token_overlaps():
    assert has_informative_token_overlap("Clauude", "Claude") is True


def test_candidate_names_dedupe_and_handle_string_alias():
    entry = {
        "app_name": "Genie AI Chatbot",
        "name": "genie ai chatbot",
        "aliases": "Genie",
    }
    assert candidate_names(entry, "app_name") == ["Genie AI Chatbot", "Genie"]
    entry_list = {"product_name": "Claude", "aliases": ["Claude ", "Claude AI"]}
    assert candidate_names(entry_list, "product_name") == ["Claude", "Claude AI"]


def test_best_fuzzy_match_exact_beats_fuzzy_and_guard_filters_generic():
    match = best_fuzzy_match("Claude", ["Claude", "Claude AI"])
    assert match is not None
    assert match[2] == "Claude"
    assert match[1] == 1
    # Only a shared generic word: no admissible candidate.
    assert best_fuzzy_match("Unknown Assistant", ["GAI Assistant"]) is None
