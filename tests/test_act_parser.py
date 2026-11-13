"""BNS, BNSS and BSA: every Section of the official India Code text, verbatim."""

import re

import pytest

EXPECTED_SECTIONS = {"bns": 358, "bnss": 531, "bsa": 170}


@pytest.mark.parametrize("source_id,count", EXPECTED_SECTIONS.items())
def test_every_section_present(all_provisions, source_id, count):
    numbers = {int(re.match(r"\d+", n).group()) for unit, n in all_provisions[source_id] if unit == "Section"}
    assert numbers == set(range(1, count + 1))


@pytest.mark.parametrize("source_id,number,heading", [
    ("bns", "63", "Rape"),
    ("bns", "103", "Punishment for murder"),
    ("bns", "255", "Public servant disobeying direction of law with intent to save person from punishment or property from forfeiture"),
    ("bns", "303", "Theft"),
    ("bns", "318", "Cheating"),
    ("bnss", "35", "When police may arrest without warrant"),
    ("bnss", "47", "Person arrested to be informed of grounds of arrest and of right to bail"),
    ("bnss", "58", "Person arrested not to be detained more than twenty-four hours"),
    ("bnss", "173", "Information in cognizable cases"),
    ("bnss", "482", "Direction for grant of bail to person apprehending arrest"),
    ("bsa", "23", "Confession to police officer"),
    ("bsa", "63", "Admissibility of electronic records"),
])
def test_exact_headings(all_provisions, source_id, number, heading):
    assert all_provisions[source_id][("Section", number)].heading == heading


def test_verbatim_text(all_provisions):
    bns103 = all_provisions["bns"][("Section", "103")].text
    assert bns103.startswith("(1) Whoever commits murder shall be punished with death or imprisonment for life")
    bnss58 = all_provisions["bnss"][("Section", "58")].text
    assert bnss58.startswith("No police officer shall detain in custody a person arrested without warrant")
    assert "twenty-four hours" in bnss58


def test_chapters(all_provisions):
    assert all_provisions["bns"][("Section", "103")].part == "Chapter VI — Of Offences Affecting The Human Body"
    assert all_provisions["bnss"][("Section", "480")].part == "Chapter XXXV — Provisions As To Bail And Bonds"
    # BNSS Chapter V's heading is absent from the PDF text layer: labelled honestly, not guessed.
    assert "heading missing" in all_provisions["bnss"][("Section", "35")].part


def test_no_watermark_in_text(all_provisions):
    for source_id in EXPECTED_SECTIONS:
        for provision in all_provisions[source_id].values():
            assert "IndiaCode" not in provision.text, provision.key
