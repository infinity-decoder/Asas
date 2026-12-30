# asas-idn

Checks Urdu domain names, encodes them for DNS, and tells you when two names are easily confused.

It covers the roadmap item "Validate Urdu-script domain encoding and normalization". It never uses the network: it does no DNS lookups and registers nothing.

## The problem it solves

One word typed on two keyboards can be two different domains:

| Typed on | Name | Encoded for DNS |
|---|---|---|
| Urdu keyboard | دکان | `xn--mgbp4e7t` |
| Arabic keyboard | دكان | `xn--mgbp4dn` |

The two look alike because the letter ک has a separate Arabic form, ك. Browsers treat them as different sites, so someone could register the second to impersonate the first. `asas-idn` turns both into the same name.

[RULES.md](RULES.md) lists every rule, where it comes from, and what an Urdu language specialist still needs to review.

## Install

You need Python 3.10 or later. From this folder:

```sh
python -m venv .venv
. .venv/bin/activate        # on Windows: .venv\Scripts\activate
pip install -e ".[test]"
```

## Command line

```console
$ asas-idn check دكان
دکان
  encoded: xn--mgbp4e7t
  Arabic letter: ك U+0643 became ک U+06A9

$ asas-idn check "آن لائن"
آن لائن
  rejected: A name cannot contain a space. Join the words or use a hyphen.

$ asas-idn compare کہا کھا
confusable
```

`check` takes any number of names, and `--json` prints the full result for each. `compare` prints `same`, `confusable` or `different`. Both exit with 0, or with 1 if a name was rejected.

## Python

```python
from asas_idn import check, compare

result = check("دكان")
result.ok        # True
result.name      # "دکان", the standard form
result.ascii     # "xn--mgbp4e7t", the form for DNS
result.changes   # what was converted, so you can tell the user
result.problems  # why the name was rejected, if it was
result.key       # equal for two names that are easily confused

compare("کہا", "کھا")   # "confusable"
```

A registry would allow each `name` once, and hold a new name for review if its `key` is already taken. Do not refuse such names automatically: about one dictionary word in eight shares its key with another word.

## Tests

```sh
pytest
```

[`tests/vectors.json`](tests/vectors.json) holds the examples, with the expected result for each. It is plain JSON so that a browser extension or Android app can be tested against the same cases.

### Checking the tables against ICANN

Five tests compare our letter tables with ICANN's published rules for Arabic script. They are skipped unless you download ICANN's two files:

```sh
mkdir -p icann
for name in script language; do
  curl -fL -o "icann/lgr-second-level-arabic-$name-31may22-en.xml" \
    "https://raw.githubusercontent.com/icann/lgr-django/master/src/lgr_web/resources/idn_ref/second-level-reference-lgr/lgr-second-level-arabic-$name-31may22-en.xml"
done
ICANN_LGR_DIR=icann pytest
```

## Limits

- An Urdu language specialist has not reviewed the rules yet.
- It covers Urdu only. Sindhi, Pashto and Pakistan's other languages use letters that it rejects.
- It compares names with each other. It does not know about brands, or about words that sound alike.
