# Rules for Urdu names

**Status: not yet reviewed by an Urdu language specialist.** The questions for that review are at the end.

"ICANN's rules" below means its [reference rules for Arabic script](https://github.com/icann/lgr-django/tree/master/src/lgr_web/resources/idn_ref/second-level-reference-lgr), version 3, dated 31 May 2022. IANA now lists [version 4](https://www.iana.org/domains/lgrs/reference/2026-08-13/arabic-script), dated 13 August 2026. These rules have not been compared with it yet.

ICANN's own checking tool, [lgr-core](https://github.com/icann/lgr-core), accepts every name we gave it that `check` accepts: 104,883 dictionary words and 20,000 random names.

## What a name can contain

| Rule | Why |
|---|---|
| 45 Urdu letters | 42 are the letters in ICANN's Urdu list. We added أ, ؤ and ۂ, which ICANN allows for Arabic script but leaves out of that list. ؤ alone appears in 2% of Urdu dictionary words, such as گاؤں. |
| Digits, but not first | The internet standard for right-to-left names requires a letter first ([RFC 5893, section 2](https://www.rfc-editor.org/rfc/rfc5893#section-2)). This rules out ۷۸۶ on its own. |
| One kind of digit per word | The standard forbids mixing Arabic ٤ with Urdu ۴ ([RFC 5892, appendix A.8](https://www.rfc-editor.org/rfc/rfc5892#appendix-A.8)). We apply the same rule to 4. |
| Hyphens, but not first, last, or third and fourth together | [RFC 5891, section 4.2.3.1](https://www.rfc-editor.org/rfc/rfc5891#section-4.2.3.1) |
| At most 63 characters between dots and 253 in total, once encoded | [RFC 1035, section 2.3.4](https://www.rfc-editor.org/rfc/rfc1035#section-2.3.4) |

Everything else is rejected with a reason: spaces, punctuation, emoji, letters from other alphabets, and hidden characters such as the zero width non-joiner.

Ordinary parts of an address, such as `example` in `دکان.example`, follow the usual rules for domain names.

## What is converted

An address should work from any keyboard. ICANN's example is someone in Pakistan who types مکۃ and cannot reach a site registered as مكة. The user is told about every conversion in this table.

| Typed | Becomes | Why |
|---|---|---|
| ك | ک | Arabic keyboard |
| ي or ى | ی | Arabic keyboard |
| ه | ہ | Arabic keyboard |
| ة | ۃ | Arabic keyboard |
| 4 or ٤ | ۴ | ICANN treats the three kinds of digit as the same. The [Urdu keyboard on Windows](https://github.com/unicode-org/cldr/blob/release-43/keyboards/windows/ur-t-k0-windows.xml) types 4. |
| Zer, zabar, pesh, tashdeed and similar marks | Left out | They are usually optional in Urdu, and ICANN's rules do not allow them in names. |
| ـ (tatweel) | Left out | It only stretches a word. |
| ۔ instead of a dot | . | The Urdu keyboard on Windows types ۔ on its full stop key. |
| Display forms such as ﺩ | د | Some PDFs produce them when text is copied. |

The letter conversions are ICANN's, with one exception: see question 3.

Two changes are made without telling the user, because the name is the same: ی with a separately typed hamza becomes ئ, and capitals in the ordinary parts of an address become small letters.

## Which names are easily confused

Two names are confusable if they differ only within one of these groups:

| Group | Example |
|---|---|
| ا آ أ | انا, آنا |
| و ؤ | بھاو, بھاؤ |
| ی ئ ے | میری, میرے |
| ہ ھ ۂ ۃ | کہا, کھا |
| ن ں | مان, ماں |

These are ICANN's groups, cut down to the letters we accept. We left out one pair, ف and ق. As we read ICANN's table, they are linked only because of ڢ and ڧ, two letters used in parts of Africa, which we reject.

The groups are broad on purpose. The dictionary words come from the [Urduhack word list](https://github.com/urduhack/urdu-words), and 13,172 of them (13%) can be confused with another word in the list. Many of those pairs are honest, like میری and میرے. So a match is a reason for a person to look, not a reason to refuse the name.

## Questions for the reviewer

1. Is it right to accept أ, ؤ and ۂ?
2. ICANN's rules do not include ۓ, so we reject it. Is ئے always an acceptable spelling?
3. ه on an Arabic keyboard could mean ہ or ھ. We always read it as ہ, so كهانا becomes کہانا and never کھانا. Should we ask the user instead?
4. Should ة become ۃ, as ICANN has it, or ہ or ت as in everyday Urdu spelling?
5. Leaving out vowel marks makes اِس and اُس the same name. Is that acceptable?
6. Are the confusable groups right for Urdu readers? For example, should ف and ق be one, or ر and ڑ?
