import pytest

from subtitlekit.core.encoding import guess_legacy_encoding


@pytest.mark.parametrize(
    "text, encoding",
    [
        ("Καλημέρα κόσμε", "cp1253"),
        ("Άλφα", "cp1253"),
        ("Άλφα", "iso-8859-7"),
        # 0xA2 is "’" in iso-8859-7 and "Ά" in cp1253.
        ("Απ’ όλα", "iso-8859-7"),
        # 0xB6 is "Ά" in iso-8859-7 and "¶" in cp1253.
        ("Ά, εντάξει.", "iso-8859-7"),
        ("Ά, εντάξει.", "cp1253"),
        ("ΟΧΙ ΤΩΡΑ", "cp1253"),
        ("ΑΠ’ ΟΛΑ", "iso-8859-7"),
        # Ties go to the reading without stray symbols (¤, ¶, C1 controls).
        ("Κοστίζει 10€.", "iso-8859-7"),
        ("Από το ’90, Άννα.", "iso-8859-7"),
        ("Ναι…", "cp1253"),
        ("12 χλμ²", "cp1253"),
        ("ΝΈΟ…", "cp1253"),
    ],
)
def test_guess_legacy_encoding_greek(text, encoding):
    assert guess_legacy_encoding(text.encode(encoding)) == encoding


def test_guess_legacy_encoding_western():
    assert guess_legacy_encoding("Café crème".encode("latin-1")) == "latin-1"


@pytest.mark.parametrize("data", [b"Hello", "Ά".encode("cp1253"), "é".encode("latin-1")])
def test_guess_legacy_encoding_without_greek_word_falls_back_to_latin1(data):
    # A lone 8-bit letter has no word context: 0xA2 is "Ά" in cp1253 and
    # "¢" in latin-1. Without a Greek word of 2+ letters, keep latin-1.
    assert guess_legacy_encoding(data) == "latin-1"


def test_guess_legacy_encoding_word_initial_iso_apostrophe_is_ambiguous():
    # Known limit: iso-8859-7 "’ντάξει" has the same bytes as cp1253
    # "Άντάξει", and both read as Greek words. The cp1253 reading wins.
    assert guess_legacy_encoding("’ντάξει, πάμε.".encode("iso-8859-7")) == "cp1253"
