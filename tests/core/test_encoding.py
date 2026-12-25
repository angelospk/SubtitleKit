import pytest

from subtitlekit.core.encoding import guess_legacy_encoding, read_srt_with_fallback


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
    assert guess_legacy_encoding("ÆØÅ".encode("cp1252")) == "latin-1"


@pytest.mark.parametrize("text", ["βενζίνη", "τζάμι", "έξτρα", "εξπρές", "μελιτζάνα"])
@pytest.mark.parametrize("encoding", ["cp1253", "iso-8859-7"])
def test_guess_legacy_encoding_accepts_lowercase_greek_rare_clusters(text, encoding):
    raw = text.encode(encoding)
    assert guess_legacy_encoding(raw) == "cp1253"
    assert raw.decode("cp1253") == text


@pytest.mark.parametrize("data", [b"Hello", "Ά".encode("cp1253"), "é".encode("latin-1")])
def test_guess_legacy_encoding_without_greek_word_falls_back_to_latin1(data):
    # A lone 8-bit letter has no word context: 0xA2 is "Ά" in cp1253 and
    # "¢" in latin-1. Without a Greek word of 2+ letters, keep latin-1.
    assert guess_legacy_encoding(data) == "latin-1"


def test_guess_legacy_encoding_word_initial_iso_apostrophe_is_ambiguous():
    # Known limit: iso-8859-7 "’ντάξει" has the same bytes as cp1253
    # "Άντάξει", and both read as Greek words. The cp1253 reading wins.
    assert guess_legacy_encoding("’ντάξει, πάμε.".encode("iso-8859-7")) == "cp1253"


def _srt(lines):
    return "".join(
        f"{i + 1}\n00:00:{i % 60:02d},000 --> 00:00:{i % 60:02d},900\n{line}\n\n"
        for i, line in enumerate(lines)
    )


@pytest.mark.parametrize("encoding", ["cp1253", "iso-8859-7", "utf-8", "utf-8-sig"])
@pytest.mark.parametrize("cues", [1, 10])
def test_read_srt_with_fallback_decodes_greek(tmp_path, encoding, cues):
    lines = [
        "Πού ήσουν χθες το βράδυ;",
        "Η μητέρα μου δουλεύει στο νοσοκομείο.",
        "Έλα, πάμε σπίτι.",
        "Όχι. Ποτέ.",
    ]
    text = _srt([lines[i % len(lines)] for i in range(cues)])
    path = tmp_path / "greek.srt"
    path.write_bytes(text.encode(encoding))
    assert read_srt_with_fallback(str(path)) == text


def test_read_srt_with_fallback_keeps_windows_1252(tmp_path):
    text = _srt(["Don’t “stop” wait… it’s café – yes — naïve", "I’m here"])
    path = tmp_path / "western.srt"
    path.write_bytes(text.encode("cp1252"))
    assert read_srt_with_fallback(str(path)) == text


def test_read_srt_with_fallback_keeps_all_high_byte_western_word(tmp_path):
    text = _srt(["ÆØÅ"])
    path = tmp_path / "danish.srt"
    path.write_bytes(text.encode("cp1252"))
    assert read_srt_with_fallback(str(path)) == text
