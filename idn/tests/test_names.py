import json
from pathlib import Path

import idna
import pytest

from asas_idn import InvalidName, check, compare, rules

EXAMPLES = json.loads(Path(__file__).with_name("vectors.json").read_text("utf-8"))


def examples(kind):
    return pytest.mark.parametrize("example", EXAMPLES[kind], ids=lambda e: e["why"])


@examples("accepted")
def test_accepted(example):
    result = check(example["given"])
    assert result.problems == ()
    assert result.ok
    assert result.name == example["name"]
    assert result.ascii == example["ascii"]
    assert bool(result.changes) == example["changed"]


@examples("rejected")
def test_rejected(example):
    result = check(example["given"])
    assert [problem.code for problem in result.problems] == [example["problem"]]
    assert not result.ok
    assert (result.name, result.ascii, result.key) == (None, None, None)


@examples("compared")
def test_compared(example):
    assert compare(example["a"], example["b"]) == example["result"]
    assert compare(example["b"], example["a"]) == example["result"]


@examples("accepted")
def test_checking_an_accepted_name_again_changes_nothing(example):
    first = check(example["given"])
    for again in (check(first.name), check(first.ascii)):
        assert (again.name, again.ascii, again.changes) == (first.name, first.ascii, ())


def test_changes_say_what_was_replaced():
    changes = check("\u062f\u0643\u0627\u0646\u06d4\u0643\u064f24").changes
    assert [(change.before, change.after) for change in changes] == [
        ("\u06d4", "."),
        ("\u0643", "\u06a9"),  # once, although it occurs twice
        ("\u064f", ""),
        ("24", "\u06f2\u06f4"),
    ]


def test_all_problems_are_reported_together():
    problems = check("a!a\u062f\u200c.-\u0628").problems
    assert [(problem.code, problem.text) for problem in problems] == [
        ("other-alphabet", "a"),
        ("not-allowed", "!"),
        ("hidden", "\u200c"),
        ("hyphen", "-\u0628"),
    ]


def test_problem_names_the_character_because_it_may_not_be_visible():
    (problem,) = check("\u200f\u062f\u06a9\u0627\u0646").problems
    assert "U+200F RIGHT-TO-LEFT MARK" in problem.message


@pytest.mark.parametrize("letter", sorted(rules.LETTERS), ids=lambda c: f"{ord(c):04X}")
def test_every_letter_is_valid_anywhere_in_a_name(letter):
    name = f"{letter}\u062f{letter}\u062f{letter}"
    result = check(name)
    assert result.name == name
    assert idna.decode(result.ascii) == name


def test_a_label_can_be_exactly_63_characters_once_encoded():
    assert check("\u06a9." + "a" * 63).ok
    assert not check("\u06a9." + "a" * 64).ok


def test_a_name_can_be_exactly_253_characters_once_encoded():
    longest = "\u062f\u06a9\u0627\u0646" + ("." + "a" * 63) * 3 + "." + "a" * 48
    assert len(check(longest).ascii) == 253
    assert [problem.code for problem in check(longest + "a").problems] == ["too-long"]


def test_very_long_input_is_refused_before_it_is_processed():
    # Processing it would report "!" instead.
    assert [problem.code for problem in check("!" * 1001).problems] == ["too-long"]


def test_compare_refuses_a_rejected_name_on_either_side():
    good, bad = "\u062f\u06a9\u0627\u0646", "\u0622\u0646 \u0644\u0627\u0626\u0646"
    for pair in ((good, bad), (bad, good)):
        with pytest.raises(InvalidName, match="cannot contain a space") as error:
            compare(*pair)
        assert error.value.result.given == bad
