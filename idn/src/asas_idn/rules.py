"""The letter tables behind asas_idn.

RULES.md explains each choice. Code points are written as escapes because the
letters this package exists to tell apart look the same in an editor.
"""

LETTERS = frozenset(
    # The "urdu-language" class in ICANN's second-level reference rules.
    "\u0621\u0622\u0626\u0627\u0628"  # ء آ ئ ا ب
    "\u062a\u062b\u062c\u062d\u062e\u062f"  # ت ث ج ح خ د
    "\u0630\u0631\u0632\u0633\u0634\u0635\u0636"  # ذ ر ز س ش ص ض
    "\u0637\u0638\u0639\u063a"  # ط ظ ع غ
    "\u0641\u0642\u0644\u0645\u0646\u0648"  # ف ق ل م ن و
    "\u0679\u067e\u0686\u0688\u0691\u0698"  # ٹ پ چ ڈ ڑ ژ
    "\u06a9\u06af\u06ba\u06be\u06c1\u06c3\u06cc\u06d2"  # ک گ ں ھ ہ ۃ ی ے
    # In ICANN's Arabic-script rules but not its Urdu class. Urdu needs them.
    "\u0623\u0624\u06c2"  # أ ؤ ۂ
)

# Letters typed on an Arabic keyboard, and the Urdu letter each stands for.
ARABIC_TO_URDU = {
    "\u0643": "\u06a9",  # ك -> ک
    "\u064a": "\u06cc",  # ي -> ی
    "\u0649": "\u06cc",  # ى -> ی
    "\u0647": "\u06c1",  # ه -> ہ
    "\u0629": "\u06c3",  # ة -> ۃ
}

# Signs that Urdu writers may leave out. No domain name can carry them.
OPTIONAL_MARKS = frozenset(
    "\u0640"  # tatweel, which only stretches a word
    "\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652"  # zabar, zer, pesh...
    "\u0656\u0657\u0658\u0670"  # khari zer, ulta pesh, noon ghunna mark, khari zabar
)

URDU_DIGITS = "\u06f0\u06f1\u06f2\u06f3\u06f4\u06f5\u06f6\u06f7\u06f8\u06f9"
ARABIC_DIGITS = "\u0660\u0661\u0662\u0663\u0664\u0665\u0666\u0667\u0668\u0669"
DIGIT_SETS = ("0123456789", ARABIC_DIGITS, URDU_DIGITS)

# Letters ICANN treats as variants of each other: easily mistaken in a name.
CONFUSABLE = (
    "\u0627\u0622\u0623",  # ا آ أ
    "\u0648\u0624",  # و ؤ
    "\u06cc\u0626\u06d2",  # ی ئ ے
    "\u06c1\u06be\u06c2\u06c3",  # ہ ھ ۂ ۃ
    "\u0646\u06ba",  # ن ں
)
