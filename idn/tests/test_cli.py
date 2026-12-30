import json
import os
import subprocess
import sys

import pytest

from asas_idn.cli import main

DUKAN = "\u062f\u06a9\u0627\u0646"
DUKAN_ARABIC = "\u062f\u0643\u0627\u0646"
TWO_WORDS = "\u0622\u0646 \u0644\u0627\u0626\u0646"


def test_check_prints_the_name_and_its_encoded_form(capsys):
    assert main(["check", DUKAN]) == 0
    assert capsys.readouterr().out.splitlines() == [DUKAN, "  encoded: xn--mgbp4e7t"]


def test_check_shows_code_points_because_the_letters_look_the_same(capsys):
    assert main(["check", DUKAN_ARABIC + "\u064f24"]) == 0
    assert capsys.readouterr().out.splitlines()[2:] == [
        "  Arabic letter: \u0643 U+0643 became \u06a9 U+06A9",
        "  optional mark: \u064f U+064F was left out",
        "  digits: 24 became \u06f2\u06f4",
    ]


def test_check_gives_the_reason_for_a_rejection(capsys):
    assert main(["check", TWO_WORDS]) == 1
    assert capsys.readouterr().out.splitlines() == [
        TWO_WORDS,
        "  rejected: A name cannot contain a space. Join the words or use a hyphen.",
    ]


def test_a_rejected_name_does_not_list_conversions(capsys):
    main(["check", DUKAN_ARABIC + "!"])
    assert "became" not in capsys.readouterr().out


def test_one_rejected_name_among_several_fails_the_command(capsys):
    assert main(["check", TWO_WORDS, DUKAN]) == 1
    assert "xn--mgbp4e7t" in capsys.readouterr().out


def test_json_output(capsys):
    assert main(["check", "--json", DUKAN_ARABIC, TWO_WORDS]) == 1
    accepted, rejected = json.loads(capsys.readouterr().out)
    assert accepted == {
        "ok": True,
        "given": DUKAN_ARABIC,
        "name": DUKAN,
        "ascii": "xn--mgbp4e7t",
        "key": DUKAN,
        "changes": [{"before": "\u0643", "after": "\u06a9", "reason": "Arabic letter"}],
        "problems": [],
    }
    assert (rejected["ok"], rejected["ascii"]) == (False, None)
    assert rejected["problems"][0]["code"] == "space"


@pytest.mark.parametrize(
    ("other", "answer"),
    [
        (DUKAN_ARABIC, "same"),
        ("\u062f\u06a9\u0627\u06ba", "confusable"),
        ("\u0645\u06a9\u0627\u0646", "different"),
    ],
)
def test_compare_prints_one_word(capsys, other, answer):
    assert main(["compare", DUKAN, other]) == 0
    assert capsys.readouterr().out == answer + "\n"


def test_compare_explains_a_rejected_name(capsys):
    assert main(["compare", DUKAN, TWO_WORDS]) == 1
    assert "cannot contain a space" in capsys.readouterr().out


def test_wrong_usage_exits_with_2(capsys):
    with pytest.raises(SystemExit) as error:
        main([])
    assert error.value.code == 2


def run(argument, **env):
    return subprocess.run(
        [sys.executable, "-m", "asas_idn.cli", "check", argument],
        env={**os.environ, **env},
        capture_output=True,
    )


def test_urdu_output_works_when_the_console_encoding_cannot_show_it():
    """Windows falls back to such an encoding when output goes to a file."""
    done = run("xn--mgbp4e7t", PYTHONIOENCODING="cp1252")
    assert (done.returncode, done.stderr) == (0, b"")
    assert DUKAN in done.stdout.decode("utf-8")


@pytest.mark.skipif(sys.platform == "win32", reason="arguments are text on Windows")
def test_input_that_is_not_text_is_rejected_without_a_crash():
    done = run(b"\xff", PYTHONUTF8="1")
    assert (done.returncode, done.stderr) == (1, b"")
    assert b"rejected" in done.stdout
