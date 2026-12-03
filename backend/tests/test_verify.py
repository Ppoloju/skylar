"""Phase 8.5: a claim is flagged when the source it names does not say it."""

from __future__ import annotations

from core.untrusted import UntrustedText
from research.pipeline import Source
from research.verify import cited_numbers, split_claims, verify_claims

CACHE_TEXT = (
    "A cache stores a response and reuses it, which saves a request. "
    "Headers such as Cache-Control decide how long a response stays fresh."
)
OTHER_TEXT = "The article is about gardening, soil and tomatoes."


def _source(number: int, text: str) -> Source:
    return Source(
        number=number,
        title=f"Source {number}",
        url=f"https://example.org/{number}",
        text=UntrustedText(text, source=f"https://example.org/{number}"),
    )


def _checked(answer: str, *texts: str) -> tuple[tuple[str, bool], ...]:
    sources = [_source(number, text) for number, text in enumerate(texts, start=1)]
    return tuple((claim.text, claim.supported) for claim in verify_claims(answer, sources))


def test_citation_markers_are_read_in_order() -> None:
    assert cited_numbers("One [2], then [1] and [2] again, and [12].") == (2, 1, 2, 12)
    assert cited_numbers("no markers here") == ()


def test_claims_are_bullets_and_sentences_of_a_useful_length() -> None:
    answer = "- Caching saves a request.\nIt is fast. Fine.\nSources:\n- One more claim here"

    # "It is fast." is three words: too short to weigh, so it is left alone.
    assert split_claims(answer) == [
        "Caching saves a request.",
        "One more claim here",
    ]


def test_a_lead_in_line_is_not_a_claim() -> None:
    answer = "Here are the key points:\n- Caching saves a request."

    # The opener introduces the bullet; on its own it asserts nothing.
    assert split_claims(answer) == ["Caching saves a request."]


def test_a_markdown_heading_is_not_a_claim() -> None:
    answer = "## Key points\nCaching saves a request and reuses it."

    assert split_claims(answer) == ["Caching saves a request and reuses it."]


def test_a_decimal_number_does_not_split_a_sentence() -> None:
    answer = "The limit is 2.5 seconds for a request and that is final."

    assert split_claims(answer) == [answer]


def test_a_claim_the_cited_source_supports_is_not_flagged() -> None:
    assert _checked("Caching stores a response and saves a request [1].", CACHE_TEXT) == (
        ("Caching stores a response and saves a request [1].", True),
    )


def test_a_claim_the_cited_source_does_not_say_is_flagged() -> None:
    assert _checked("Caching was invented by Alan Turing in 1953 [1].", CACHE_TEXT) == (
        ("Caching was invented by Alan Turing in 1953 [1].", False),
    )


def test_a_right_sentence_with_the_wrong_citation_is_flagged() -> None:
    # The words are in source 1, but the claim points a reader at source 2.
    checked = _checked("Caching stores a response and saves a request [2].", CACHE_TEXT, OTHER_TEXT)

    assert checked == (("Caching stores a response and saves a request [2].", False),)


def test_an_uncited_claim_is_judged_against_every_source() -> None:
    checked = _checked("The article is about gardening and soil.", CACHE_TEXT, OTHER_TEXT)

    assert checked == (("The article is about gardening and soil.", True),)


def test_a_number_has_to_appear_as_written() -> None:
    assert _checked(
        "Caching saves a request in 1950 at the server.", "Caching saves a request."
    ) == (("Caching saves a request in 1950 at the server.", False),)


def test_a_fragment_is_not_flagged() -> None:
    # Too short to weigh; flagging it would bury the claims that matter.
    assert _checked("It depends.", CACHE_TEXT) == ()


def test_each_claim_records_which_sources_it_was_checked_against() -> None:
    sources = [_source(1, CACHE_TEXT), _source(2, OTHER_TEXT)]

    claims = verify_claims(
        "Caching saves a request [1].\nGardening is about soil and tomatoes.", sources
    )

    assert [claim.sources for claim in claims] == [(1,), (1, 2)]


def test_with_no_sources_nothing_is_blamed() -> None:
    # A snippet-only turn still answers; it should not be a wall of warnings.
    claims = verify_claims("Caching saves a request for later.", ())

    assert [(claim.sources, claim.supported) for claim in claims] == [((), True)]


def test_a_claim_serialises_without_its_passage() -> None:
    claim = verify_claims("Caching saves a request [1].", [_source(1, CACHE_TEXT)])[0]

    assert claim.to_dict() == {
        "text": "Caching saves a request [1].",
        "sources": [1],
        "supported": True,
    }
