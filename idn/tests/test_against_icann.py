"""Compare our letter tables with ICANN's published Arabic-script rules.

Skipped unless ICANN_LGR_DIR points at a folder holding the two files.
README.md, "Checking the tables against ICANN", has the download commands.
"""

import os
import xml.etree.ElementTree as ET
from pathlib import Path

import pytest

from asas_idn import rules

FOLDER = os.environ.get("ICANN_LGR_DIR")
SCRIPT_FILE = "lgr-second-level-arabic-script-31may22-en.xml"
LANGUAGE_FILE = "lgr-second-level-arabic-language-31may22-en.xml"
NS = {"lgr": "urn:ietf:params:xml:ns:lgr-1.0"}

pytestmark = pytest.mark.skipif(not FOLDER, reason="ICANN_LGR_DIR is not set")


def load(filename):
    return ET.parse(Path(FOLDER) / filename).getroot()


def expand(ranges):
    """'0621-0622 0626' -> the three characters."""
    chars = set()
    for part in ranges.split():
        first, _, last = part.partition("-")
        chars |= {chr(c) for c in range(int(first, 16), int(last or first, 16) + 1)}
    return chars


@pytest.fixture(scope="module")
def icann_urdu():
    path = "lgr:rules/lgr:class[@name='urdu-language']"
    chars = expand(load(LANGUAGE_FILE).find(path, NS).text)
    return {c for c in chars if c.isalpha()}


@pytest.fixture(scope="module")
def icann_variants():
    """Every code point ICANN allows for the script -> {variant: type}."""
    found = {}
    for char in load(SCRIPT_FILE).findall("lgr:data/lgr:char", NS):
        found[chr(int(char.get("cp"), 16))] = {
            chr(int(var.get("cp"), 16)): var.get("type")
            for var in char.findall("lgr:var", NS)
        }
    return found


def test_letters_are_icanns_urdu_letters_plus_three_more(icann_urdu, icann_variants):
    added = {"\u0623", "\u0624", "\u06c2"}
    assert icann_urdu | added == rules.LETTERS
    assert added <= icann_variants.keys()


def test_every_conversion_is_a_variant_icann_wants_reachable(icann_variants):
    """ICANN marks "same letter, other keyboard" as (optionally-)activated."""
    icann = {
        (source, target)
        for source, variants in icann_variants.items()
        for target, kind in variants.items()
        if kind in ("optionally-activated", "activated")
        and source not in rules.LETTERS
        and target in rules.LETTERS
    }
    # Arabic heh can stand for either Urdu heh. We read it as the plain one.
    icann.remove(("\u0647", "\u06be"))
    assert set(rules.ARABIC_TO_URDU.items()) == icann


def test_confusable_groups_are_icanns_variant_sets(icann_variants):
    icann = {
        frozenset({letter, *icann_variants[letter]} & rules.LETTERS)
        for letter in rules.LETTERS
    }
    icann = {group for group in icann if len(group) > 1}
    # As we read it, ICANN links feh and qaf only through two letters we reject.
    icann.remove(frozenset("\u0641\u0642"))
    assert {frozenset(group) for group in rules.CONFUSABLE} == icann


def test_all_three_digit_sets_are_variants_of_each_other(icann_variants):
    for same_value in zip(*rules.DIGIT_SETS, strict=True):
        for digit in same_value:
            others = set(same_value) - {digit}
            assert others <= icann_variants[digit].keys()


def test_no_mark_we_drop_is_allowed_by_icann(icann_variants):
    assert not rules.OPTIONAL_MARKS & icann_variants.keys()
