"""The parser must recover every Article of the official PDF, verbatim."""

import re


def _int(number):
    return int(re.match(r"\d+", number).group())


def test_every_article_number_is_present(articles):
    present = {_int(n) for n in articles}
    # Article 238 has no heading in the official text: all of Part VII is "Omitted".
    assert sorted(set(range(1, 396)) - present) == [238]


def test_article_count_includes_inserted_articles(articles):
    assert len(articles) >= 480
    for inserted in ["21A", "31A", "31B", "31C", "39A", "51A", "300A", "243ZQ", "371J"]:
        assert inserted in articles, inserted


def test_all_twelve_schedules(coi_provisions):
    schedules = [p.number for p in coi_provisions if p.unit == "Schedule"]
    assert schedules == ["First", "Second", "Third", "Fourth", "Fifth", "Sixth", "Seventh",
                         "Eighth", "Ninth", "Tenth", "Eleventh", "Twelfth"]


def test_exact_headings(articles):
    expected = {
        "14": "Equality before law",
        "21": "Protection of life and personal liberty",
        "21A": "Right to education",
        "22": "Protection against arrest and detention in certain cases",
        "23": "Prohibition of traffic in human beings and forced labour",
        "32": "Remedies for enforcement of rights conferred by this Part",
        "395": "Repeals",
    }
    for number, heading in expected.items():
        assert articles[number].heading == heading


def test_verbatim_text(articles):
    assert articles["21"].text == (
        "No person shall be deprived of his life or personal liberty except according to procedure established by law."
    )
    assert articles["24"].text.startswith(
        "No child below the age of fourteen years shall be employed to work in any factory or mine"
    )


def test_omitted_articles_are_flagged(articles):
    assert articles["31"].status == "omitted"
    assert articles["21"].status == "in_force"
    assert sum(p.status == "omitted" for p in articles.values()) >= 20


def test_parts_and_pages(articles):
    assert articles["21"].part == "Part III — Fundamental Rights"
    assert articles["226"].part.startswith("Part VI")
    assert articles["352"].part.startswith("Part XVIII")
    assert articles["21"].page_start == 42


def test_no_footnotes_or_subheadings_leak_into_text(articles):
    for number in ["14", "21", "22", "23", "24", "32"]:
        text = articles[number].text
        assert "Subs. by the Constitution" not in text, number
        assert "Right against Exploitation" not in text, number
        assert not re.search(r"\(w\.e\.f\.", text), number
