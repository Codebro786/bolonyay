import dataclasses

import pytest

from src.citations import check_citations, cited_articles, find_references
from src.corpus.registry import load_sources, verify_source_file
from src.citations import ARTICLE_PATTERN as ARTICLE_REF
from src.topic_hints import TOPIC_HINTS, topic_matches


def test_manifest_has_official_metadata():
    for source in load_sources():
        assert source.official_source_page.startswith("https://")
        assert len(source.sha256) == 64
        assert source.edition


def test_checksum_mismatch_is_rejected(coi_source):
    tampered = dataclasses.replace(coi_source, sha256="0" * 64)
    with pytest.raises(ValueError, match="Checksum mismatch"):
        verify_source_file(tampered)


def test_missing_file_is_reported(coi_source):
    missing = dataclasses.replace(coi_source, file="does-not-exist.pdf")
    with pytest.raises(FileNotFoundError, match="Download it from https://"):
        verify_source_file(missing)


@pytest.mark.parametrize("query,expected", [
    ("Explain Article 21A", ["21A"]),
    ("art. 32 and article 226", ["32", "226"]),
    ("अनुच्छेद 21 क्या है?", ["21"]),
])
def test_explicit_article_references(query, expected):
    found = [m.group(1).replace(" ", "").upper() for m in ARTICLE_REF.finditer(query)]
    assert found == expected


def test_citation_check_flags_unretrieved_citations(sources):
    answer = ("Under Article 22 and Article 21 you have rights. Article 300A also applies. अनुच्छेद 22. "
              "Section 58 of the BNSS limits detention; BNS Section 999 does not exist.")
    result = check_citations(answer, ["coi:Article:22", "coi:Article:21", "bnss:Section:58"], sources)
    assert result["verified"] == ["Article 22", "Article 21", "BNSS Section 58"]
    assert result["unverified"] == ["Article 300A", "BNS Section 999"]
    assert cited_articles("No citations here") == []


@pytest.mark.parametrize("query,expected", [
    ("What does Section 35 BNSS say?", [("bnss", "Section", "35")]),
    ("BNS 103 punishment", [("bns", "Section", "103")]),
    ("धारा 303 भारतीय न्याय संहिता", [("bns", "Section", "303")]),
    ("Section 23 of the Bharatiya Sakshya Adhiniyam and Article 21", [("coi", "Article", "21"), ("bsa", "Section", "23")]),
    ("explain section 58", [(None, "Section", "58")]),
    ("Article 22 of the Constitution and Section 35 of BNSS", [("coi", "Article", "22"), ("bnss", "Section", "35")]),
    ("article 21a and Article 21A", [("coi", "Article", "21A")]),
])
def test_find_references(sources, query, expected):
    assert [(r.source_id, r.unit, r.number) for r in find_references(query, sources)] == expected


@pytest.mark.parametrize("query,expected", [
    ("My peaceful speech at a public meeting was stopped", ("coi", "19")),
    ("my employer is not paying salary and forcing me to work", ("coi", "23")),
    ("मेरे मालिक ने वेतन नहीं दिया", ("coi", "23")),
    ("पुलिस ने गिरफ्तार किया", ("coi", "22")),
    ("The police refused to register my FIR", ("bnss", "173")),
    ("my phone was stolen", ("bns", "303")),
    ("how do I get anticipatory bail", ("bnss", "482")),
    ("is a WhatsApp screenshot valid evidence", ("bsa", "63")),
])
def test_topic_hints(query, expected):
    assert expected in [(sid, number) for sid, _, number in topic_matches(query)]


def test_topic_hints_point_at_real_provisions(all_provisions):
    for source_id, unit, number in TOPIC_HINTS:
        provision = all_provisions[source_id].get((unit, number))
        assert provision is not None and provision.status == "in_force", (source_id, unit, number)
