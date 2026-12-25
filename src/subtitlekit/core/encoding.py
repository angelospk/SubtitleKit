"""
Utilities for robust encoding detection and handling.
"""

import unicodedata

import chardet
from typing import Tuple, Optional


# Symbols that real subtitles almost never contain, but that one Greek codec
# makes from a byte the other one reads as text: cp1253 0xA4 "¤" is "€" in
# iso-8859-7, and iso-8859-7 0x85 (a C1 control) is "…" in cp1253.
_STRAY = set("¤¶΅") | {chr(c) for c in range(0x80, 0xA0)}
_GREEK_VOWELS = set("ΑΕΗΙΟΥΩΆΈΉΊΌΎΏ")
_GREEK_RARE = set("ΖΞΨ")


def _plausible_greek(word: str) -> bool:
    """Reject all-uppercase 8-bit words that are not plausible Greek."""
    upper = word.upper()
    if word.isupper() and not any(c in _GREEK_VOWELS for c in upper):
        return False
    for i, c in enumerate(upper):
        if c not in _GREEK_RARE:
            continue
        for j in (i - 1, i + 1):
            if 0 <= j < len(upper) and upper[j].isalpha() and upper[j] not in _GREEK_VOWELS:
                return False
    return True


def _greek_letters(text: str) -> Optional[int]:
    """Count letters in all-Greek, normally cased words.

    Return None unless Greek words of 2+ letters outnumber suspect words:
    words that mix Greek with other letters, as Western text decoded as Greek
    does ("Café" -> "Cafι"), or have a capital after a small letter, as the
    wrong Greek codec does ("Απ’" -> "ΑπΆ").
    """
    letters = pure = suspect = 0
    words = "".join(c if c.isalpha() else " " for c in text).split()
    for word in words:
        greek = sum(unicodedata.name(c, "").startswith("GREEK") for c in word)
        if not greek:
            continue
        cased = word.isupper() or not any(c.isupper() for c in word[1:])
        # "Ά" inside a word is a misread iso-8859-7 apostrophe ("ΑΠ’" -> "ΑΠΆ").
        cased = cased and "Ά" not in word[1:]
        if greek == len(word) and cased and _plausible_greek(word):
            letters += greek
            pure += greek >= 2
        else:
            suspect += 1
    return letters if pure > suspect else None


def guess_legacy_encoding(data: bytes) -> str:
    """Pick the 8-bit encoding for subtitle bytes that are not UTF-8.

    Returns 'cp1253' or 'iso-8859-7' when that decoding gives Greek words,
    else 'latin-1' (the Western fallback). Deterministic, so it does not
    depend on chardet, whose guess on short lines changes between releases.
    The two Greek codecs differ in a few bytes ("Ά", "€", quotes); the one
    that yields more Greek letters wins, then the one with fewer stray
    symbols, then cp1253.

    Limits, where the bytes are ambiguous:
    - Without a Greek word of 2+ letters, input stays latin-1. A lone 0xA2 is
      "Ά" in cp1253 and "¢" in latin-1.
    - A word-initial iso-8859-7 apostrophe ("’ντάξει") has the same bytes as
      cp1253 "Άντάξει"; cp1253 wins.
    - A Western word made only of 8-bit letters can look like an uppercase
      Greek word. Implausible Greek clusters (e.g. "ÆØÅ" -> "ΖΨΕ") stay
      latin-1; genuinely ambiguous short strings still follow the Greek reading.
    """
    best, best_score = "latin-1", None
    for encoding in ("cp1253", "iso-8859-7"):
        try:
            text = data.decode(encoding)
        except UnicodeDecodeError:
            continue
        letters = _greek_letters(text)
        if letters is None:
            continue
        score = (letters, -sum(c in _STRAY for c in text))
        if best_score is None or score > best_score:
            best, best_score = encoding, score
    return best


def detect_file_encoding(file_path: str) -> Tuple[Optional[str], float]:
    """
    Detect the encoding of a file using chardet.
    
    Args:
        file_path: Path to file
        
    Returns:
        Tuple of (encoding, confidence)
    """
    with open(file_path, 'rb') as f:
        raw_data = f.read()
    
    result = chardet.detect(raw_data)
    encoding = result['encoding']
    confidence = result['confidence']
    
    return encoding, confidence


def read_srt_with_fallback(file_path: str) -> str:
    """
    Read SRT file with automatic encoding detection and fallback.
    
    Tries in order:
    1. UTF-8 with BOM (utf-8-sig)
    2. A Greek 8-bit codec when the bytes decode to Greek words
    3. chardet's confident guess (e.g. Windows-1252 for Western text)
    4. Latin-1 (fallback - never fails)
    
    Args:
        file_path: Path to SRT file
        
    Returns:
        File content as string
    """
    with open(file_path, 'rb') as f:
        raw = f.read()

    try:
        return raw.decode('utf-8-sig').replace('\r\n', '\n').replace('\r', '\n')
    except UnicodeDecodeError:
        pass

    # Greek 8-bit files are ambiguous to chardet on short cues; pick the codec
    # from the Greek words in the whole file instead of its confidence.
    greek = guess_legacy_encoding(raw)
    if greek != 'latin-1':
        return raw.decode(greek).replace('\r\n', '\n').replace('\r', '\n')
    
    encodings_to_try: list[str] = []
    # Add auto-detected encoding
    try:
        detected = chardet.detect(raw)
        detected_enc, confidence = detected.get('encoding'), detected.get('confidence', 0)
        if detected_enc and confidence > 0.7:
            # Only use if confidence is high
            if detected_enc.lower() not in [e.lower() for e in encodings_to_try]:
                encodings_to_try.append(detected_enc)
    except Exception:
        pass  # If detection fails, continue with defaults
    
    # Add common fallbacks
    encodings_to_try.extend([
        'windows-1252',  # Common Windows encoding
        'iso-8859-1',    # Latin-1
        'cp1253',        # Greek Windows
        'latin-1'        # Always succeeds
    ])
    
    last_error = None
    for encoding in encodings_to_try:
        try:
            return raw.decode(encoding).replace('\r\n', '\n').replace('\r', '\n')
        except (UnicodeDecodeError, LookupError) as e:
            last_error = e
            continue
    
    # This should never happen since latin-1 always succeeds
    raise last_error or Exception(f"Failed to read {file_path}")


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) < 2:
        print("Usage: python encoding.py <file.srt>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    
    # Detect encoding
    encoding, confidence = detect_file_encoding(file_path)
    print(f"Detected encoding: {encoding} (confidence: {confidence:.2%})")
    
    # Read with fallback
    try:
        content = read_srt_with_fallback(file_path)
        print(f"Successfully read {len(content)} characters")
    except Exception as e:
        print(f"Failed to read: {e}")
