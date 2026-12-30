# SubtitleKit

[![PyPI version](https://badge.fury.io/py/subtitlekit.svg)](https://badge.fury.io/py/subtitlekit)
[![Python 3.9+](https://img.shields.io/badge/python-3.9+-blue.svg)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
<a href="https://deepwiki.com/angelospk/SubtitleKit"><img src="https://deepwiki.com/badge.svg" alt="Ask DeepWiki"></a>

Python library, CLI, and desktop/Colab UI for cleaning, syncing, fixing timing overlaps, and optimizing SRT subtitle files. Built to streamline subtitle translation and cleanup workflows (with encoding handling tailored for Greek and multilingual SRTs).

## Features

- **Merge & sync**: Combine an original SRT with one or more helper-language SRTs into structured JSON for LLM translation workflows, with optional `ffsubsync` alignment.
- **Fix overlaps**: Detect and repair overlapping timestamps, out-of-order entries, duplicate timings, and invalid durations against a reference SRT.
- **Apply corrections**: Batch-apply text edits from a JSON corrections file.
- **Subtitle optimizer**: Remove filler interjections, collapse 3+ lines to 2 lines, adjust timing to hit target CPS (Characters Per Second), and optionally shorten stubborn lines via the Gemini API.
- **Encoding utilities**: Reliable encoding detection and fallback decoding for mis-encoded UTF-8/Greek SRT files.
- **Desktop & Colab UI**: Cross-platform GUI (`python -m subtitlekit.ui.desktop`) and Google Colab widget UI in English and Greek.

## Installation

```bash
pip install subtitlekit
```

For Google Colab UI and statistics/comparison charts:

```bash
pip install "subtitlekit[ui]"
```

## Usage

### CLI

```bash
# Merge original and helper subtitles into translation JSON
subtitlekit merge --original movie.srt --helper en.srt --helper pt.srt --output for_translation.json
# Add --skip-sync to skip ffsubsync alignment

# Fix timing overlaps using a reference file
subtitlekit overlaps --input broken.srt --reference ref.srt --output fixed.srt --window 5

# Apply text corrections from JSON
subtitlekit corrections --input subtitle.srt --corrections fixes.json --output corrected.srt

# Optimize readability and CPS
subtitlekit optimize movie.srt --interjections --line-reduction --cps --llm --api-key YOUR_GEMINI_API_KEY
```

### Python Library

```python
from subtitlekit import merge_subtitles, fix_overlaps, apply_corrections

merge_subtitles("original.srt", ["helper.srt"], "output.json")
fix_overlaps("input.srt", "reference.srt", "fixed.srt")
apply_corrections("input.srt", "corrections.json", "output.srt")
```

### Desktop App & Google Colab

Standalone builds are available under [Releases](https://github.com/angelospk/SubtitleKit/releases), or launch from Python:

```bash
python -m subtitlekit.ui.desktop
```

In Google Colab ([open notebook](https://colab.research.google.com/drive/1lvdSX7aNhNknLs9laxfTeKdK_xNUvLOY?usp=sharing)):

```python
!pip install "subtitlekit[ui]"
from subtitlekit.ui import show_ui
show_ui(lang="en")  # or "el" for Greek
```

## Development

```bash
git clone https://github.com/angelospk/SubtitleKit.git
cd SubtitleKit
pip install -e ".[dev]"
pre-commit install
pytest -v
```

## License

MIT. See [LICENSE](LICENSE).
