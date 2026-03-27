# Arabic Word Collection & Translation Tool

A toolkit for scraping, translating, and exploring Arabic words — built around a dataset preserved from [kalimmat.com](https://kalimmat.com/).

## Project Structure

```
arabic/
├── words.py              # Scrape Arabic words from kalimmat.com
├── readJson.py           # Read and filter scraped JSON datasets
├── arabic.py             # CLI: filter words by known letters + translate
├── Datasets/
│   └── Trans.py          # Batch-translate word datasets using googletrans
├── Translation/
│   ├── translation.py    # Translate & transliterate using MarianMT + camel-tools
│   ├── sd.py             # Tkinter GUI: filter and browse translated words
│   └── full.py           # Tkinter GUI: extended version with edit support
├── realwords/
│   └── real.py           # Validate translations via local Ollama LLM
└── translation checker/
    └── reverso_api/      # Bundled Reverso API wrapper
```

## Dataset Files

| File | Description |
|------|-------------|
| `startWithWords.json` | Common-dictionary words scraped by starting letter |
| `endsWithWords.json` | Common-dictionary words scraped by ending letter |
| `startWithWordSome.json` / `endsWithWordsSome.json` | Official-dictionary variants |
| `Translation/translated.json` | Words with English translation + phonetic pronunciation |
| `realwords/filtered.json` | Translations validated as real English words |

## Usage

### 1. Scrape words from kalimmat.com
```bash
python words.py
```
Outputs `startWithWords.json` or `endsWithWords.json` depending on the URL selected in the script.

### 2. CLI word explorer
```bash
python arabic.py
```
Enter Arabic letters you know; get matching words translated to English via Google Translate.

### 3. Translate & transliterate a dataset
```bash
cd Translation
python translation.py
```
Reads `jsonformatter.txt`, translates with MarianMT, transliterates with camel-tools, outputs `translated.json`.

### 4. GUI word browser
```bash
cd Translation
python sd.py   # or full.py for the extended version
```
Select Arabic letters to filter and browse matching translated words.

### 5. Validate translations with Ollama
```bash
cd realwords
python real.py
```
Requires a running [Ollama](https://ollama.ai) instance (`qwen2.5:32b-instruct` by default). Filters `translated.json` down to real English words only.

## Installation

```bash
pip install -r requirements.txt
```

> **Note:** `camel-tools` requires additional data download after installing:
> ```bash
> camel_data -i defaults
> ```

> **Note:** `torch` installation varies by platform/CUDA version. See [pytorch.org](https://pytorch.org/get-started/locally/) for the right command for your system.

## Requirements

- Python 3.8+
- Windows (GUI apps use `pywinstyles` for title bar theming)
- GPU recommended for `translation.py` (falls back to CPU)
- Local Ollama instance for `realwords/real.py`

## License

MIT — see [LICENSE](LICENSE)

## Acknowledgments

Dataset sourced from [kalimmat.com](https://kalimmat.com/). All credit for the word content goes to their team. This dataset was created purely for preservation purposes.
