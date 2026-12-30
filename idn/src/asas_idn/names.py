"""Check Urdu domain names, encode them, and compare them."""

import unicodedata
from dataclasses import dataclass

import idna

from . import rules

MAX_INPUT = 1000  # A name is at most 253 characters; this leaves room for marks.
MAX_LABEL = 63
MAX_NAME = 253

FULL_STOP = "\u06d4"
YEH_AND_HAMZA = "\u06cc\u0654"  # Unicode does not join these two by itself.
YEH_WITH_HAMZA = "\u0626"

ALL_DIGITS = "".join(rules.DIGIT_SETS)
TO_URDU_DIGITS = str.maketrans(ALL_DIGITS, rules.URDU_DIGITS * 3)
TO_KEY = str.maketrans({c: group[0] for group in rules.CONFUSABLE for c in group})

URDU_CHARACTERS = rules.LETTERS | set(rules.URDU_DIGITS) | {"-"}
ORDINARY_CHARACTERS = frozenset("abcdefghijklmnopqrstuvwxyz0123456789-")


@dataclass(frozen=True)
class Change:
    """Something in the name that was replaced, or left out if `after` is empty."""

    before: str
    after: str
    reason: str


@dataclass(frozen=True)
class Problem:
    """Why a name was rejected. `code` is stable; `message` is for people."""

    code: str
    message: str
    text: str


@dataclass(frozen=True)
class Result:
    """What `check` found. `name`, `ascii` and `key` are None if rejected."""

    given: str
    name: str | None = None
    ascii: str | None = None
    key: str | None = None  # Equal keys mean the names are easily confused.
    changes: tuple[Change, ...] = ()
    problems: tuple[Problem, ...] = ()

    @property
    def ok(self) -> bool:
        return not self.problems


class InvalidName(ValueError):
    """Raised by `compare` for a name that `check` rejects."""

    def __init__(self, result: Result):
        super().__init__(" ".join(problem.message for problem in result.problems))
        self.result = result


def check(name: str) -> Result:
    """Return the standard form of an Urdu name, or the reasons to reject it."""
    changes: list[Change] = []
    problems: list[Problem] = []

    def result(**accepted: str) -> Result:
        # dict.fromkeys drops repeats and keeps the order.
        return Result(
            name,
            changes=tuple(dict.fromkeys(changes)),
            problems=tuple(dict.fromkeys(problems)),
            **accepted,
        )

    if len(name) > MAX_INPUT:
        message = f"This is too long. A name has at most {MAX_NAME} characters."
        problems.append(Problem("too-long", message, name))
        return result()

    labels = [_decode(label, problems) for label in _split(name.strip(), changes)]
    if problems:
        return result()

    labels = [_standard_form(label, changes, problems) for label in labels]
    if labels == [""]:
        problems.append(Problem("empty", "There is no name here.", name))
    elif all(label.isascii() for label in labels):
        problems.append(Problem("no-urdu", "This name has no Urdu letters.", name))
    else:
        for label in labels:
            _check_label(label, problems)
    if problems:
        return result()

    standard = ".".join(labels)
    if len(".".join(map(_encode, labels))) > MAX_NAME:
        message = f"Shorten the name to {MAX_NAME} characters or fewer, once encoded."
        problems.append(Problem("too-long", message, standard))
        return result()

    return result(
        name=standard,
        # The idna package has the last word on what the standard allows.
        ascii=idna.encode(standard).decode("ascii"),
        key=standard.translate(TO_KEY),
    )


def compare(first: str, second: str) -> str:
    """Return "same", "confusable" or "different"."""
    a, b = check(first), check(second)
    for result in (a, b):
        if not result.ok:
            raise InvalidName(result)
    if a.name == b.name:
        return "same"
    return "confusable" if a.key == b.key else "different"


def _split(name: str, changes: list[Change]) -> list[str]:
    plain = []
    for char in name:
        replacement = unicodedata.normalize("NFKC", char)
        if replacement != char:
            changes.append(Change(char, replacement, "display form"))
        plain.append(replacement)
    name = "".join(plain)

    if FULL_STOP in name:
        changes.append(Change(FULL_STOP, ".", "Urdu full stop"))
        name = name.replace(FULL_STOP, ".")
    return name.removesuffix(".").split(".")


def _decode(label: str, problems: list[Problem]) -> str:
    """Decode an xn-- label, leaving it to our own rules to judge the result.

    Browsers encode some characters that the standard forbids, such as tatweel.
    """
    if not label.lower().startswith("xn--"):
        return label
    try:
        decoded = label[4:].encode("ascii").decode("punycode")
    except UnicodeError:
        decoded = ""
    if decoded.isascii():
        message = f"The encoded name {label} is not valid."
        problems.append(Problem("bad-encoding", message, label))
    return decoded


def _standard_form(label: str, changes: list[Change], problems: list[Problem]) -> str:
    chars = []
    for char in label:
        if char in rules.ARABIC_TO_URDU:
            urdu = rules.ARABIC_TO_URDU[char]
            changes.append(Change(char, urdu, "Arabic letter"))
            chars.append(urdu)
        elif char in rules.OPTIONAL_MARKS:
            changes.append(Change(char, "", "optional mark"))
        else:
            chars.append(char)
    label = "".join(chars).replace(YEH_AND_HAMZA, YEH_WITH_HAMZA)
    label = unicodedata.normalize("NFC", label)
    if label.isascii():
        return label.lower()

    digits = "".join(char for char in label if char in ALL_DIGITS)
    if sum(not set(digits).isdisjoint(kind) for kind in rules.DIGIT_SETS) > 1:
        message = f"Different kinds of digit are mixed here: {digits}. Use one kind."
        problems.append(Problem("mixed-digits", message, digits))
    elif digits != digits.translate(TO_URDU_DIGITS):
        urdu = digits.translate(TO_URDU_DIGITS)
        changes.append(Change(digits, urdu, "digits"))
    return label.translate(TO_URDU_DIGITS)


def _check_label(label: str, problems: list[Problem]) -> None:
    if not label:
        message = "Part of the name is empty. Look for a doubled or misplaced dot."
        problems.append(Problem("empty", message, label))
        return

    allowed = ORDINARY_CHARACTERS if label.isascii() else URDU_CHARACTERS
    for char in label:
        if char not in allowed:
            problems.append(_explain(char))

    if label[0] in ALL_DIGITS:
        message = f"Put a letter before the digits in {label}."
        problems.append(Problem("leading-digit", message, label))
    if label.startswith("-") or label.endswith("-") or label[2:4] == "--":
        message = (
            f"Move the hyphen in {label}. It cannot be first, last, "
            "or doubled after the second letter."
        )
        problems.append(Problem("hyphen", message, label))
    if len(_encode(label)) > MAX_LABEL:
        message = f"Shorten {label} to {MAX_LABEL} characters or fewer, once encoded."
        problems.append(Problem("too-long", message, label))


def _explain(char: str) -> Problem:
    category = unicodedata.category(char)
    title = unicodedata.name(char, "unnamed")
    code_point = f"U+{ord(char):04X} {title}"

    if char.isspace():
        message = "A name cannot contain a space. Join the words or use a hyphen."
        return Problem("space", message, char)
    if category in ("Cc", "Cf"):
        message = f"There is a hidden character here ({code_point}). Retype the name."
        return Problem("hidden", message, char)
    if category[0] in "LM" and title.startswith("ARABIC"):
        message = f"The character {char} ({code_point}) is not used in Urdu names."
        return Problem("not-urdu", message, char)
    if category[0] == "L":
        message = f"The letter {char} ({code_point}) is from another alphabet."
        return Problem("other-alphabet", message, char)
    message = f"The character {char} ({code_point}) cannot be used in a name."
    return Problem("not-allowed", message, char)


def _encode(label: str) -> str:
    if label.isascii():
        return label
    return "xn--" + label.encode("punycode").decode("ascii")
