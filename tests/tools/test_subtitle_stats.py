from subtitlekit.tools.subtitle_stats import analyze_subtitles_from_bytes, SubtitleData

def test_analyze_subtitles_from_bytes():
    srt_bytes = b"1\n00:00:01,000 --> 00:00:02,000\nHello world\n\n"
    df, stats = analyze_subtitles_from_bytes(srt_bytes, "test.srt")
    assert stats["total_lines"] == 1
    assert stats["avg_cps"] == 11.0  # 11 chars / 1 sec
    assert stats["problematic_count"] == 0

def test_analyze_subtitles_from_bytes_high_cps():
    srt_bytes = b"1\n00:00:01,000 --> 00:00:01,500\nThis is a very long text that must have high CPS indeed!\n\n"
    df, stats = analyze_subtitles_from_bytes(srt_bytes, "fast.srt")
    assert stats["total_lines"] == 1
    assert stats["avg_cps"] > 20.0
    assert stats["problematic_count"] == 1


import pytest


def _srt(text: str) -> str:
    return f"1\n00:00:01,000 --> 00:00:03,000\n{text}\n\n"


@pytest.mark.parametrize("encoding", ["utf-8", "cp1253"])
def test_analyze_subtitles_from_bytes_decodes_greek(encoding):
    expected = "Καλημέρα κόσμε"
    df, _ = analyze_subtitles_from_bytes(_srt(expected).encode(encoding), "greek.srt")
    assert df.iloc[0]["Full_Text"] == expected


def test_analyze_subtitles_from_bytes_keeps_latin1_western_text():
    expected = "Café crème, déjà vu"
    df, _ = analyze_subtitles_from_bytes(_srt(expected).encode("latin-1"), "french.srt")
    assert df.iloc[0]["Full_Text"] == expected
