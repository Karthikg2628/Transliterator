# Dynamic Transliteration System

[![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Docker](https://img.shields.io/badge/Docker-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)
[![ICU](https://img.shields.io/badge/ICU-CC0000?style=for-the-badge)](https://icu.unicode.org/)

A multi-provider transliteration service built during a professional internship at **Lentera**.
It converts Latin-script input into 20+ target writing systems and — critically — was built to
answer an engineering question: *which transliteration backend is actually viable in production?*

Rather than committing to one library up front, the system implements a **pluggable provider
architecture** so that ICU, Argos Translate, LibreTranslate and a pure-Python library can be
benchmarked against identical inputs through one API.

## The Problem

"Transliteration" and "translation" are routinely conflated, and most off-the-shelf libraries
solve the second while claiming the first. Transliteration is a **script conversion** —
`namaste` → `नमस्ते` — preserving pronunciation, not meaning. Translation changes the words.

Each candidate was therefore evaluated on one axis above all: *does it perform true
transliteration, or is it a translation engine in disguise?* The `is_true_transliteration`
flag in the provider registry records that verdict.

## Provider Comparison

| Provider | Type | True transliteration | Finding |
|---|---|---|---|
| **ICU / PyICU** | Adapter | ✅ Yes | **Recommended.** Broadest script coverage; needs native ICU libraries, which Docker solves. |
| **Python Transliterate** | Open source | ✅ Yes | Works, but limited language coverage. |
| **Argos Translate** | Comparison | ❌ No | Translation-focused — rejected. |
| **LibreTranslate** | Comparison | ❌ No | Translation-focused — rejected. |
| **Mock** | Workflow validation | ❌ No | Exercises the widget/page-replacement flow without a real backend. |

**Conclusion:** ICU was selected. The PyICU native-dependency problem — the main argument
against it on Windows — is eliminated by containerising the backend.

## Supported Scripts

23 language targets via ICU transforms:

| Script family | Languages |
|---|---|
| **Indic** | Hindi, Tamil, Telugu, Kannada, Malayalam, Gujarati |
| **Cyrillic** | Russian, Ukrainian, Bulgarian, Serbian |
| **East Asian** | Japanese (Hiragana/Katakana), Korean, Chinese (Pinyin, Phonetic, Simplified ⇄ Traditional) |
| **Middle Eastern** | Arabic, Hebrew, Armenian, Georgian |
| **Other** | Greek, Thai |

Chinese phonetic conversion uses a custom handler (`_run_custom_chinese_phonetic`) because the
stock `Han-Latin` transform does not round-trip acceptably for the project's use case.

## Architecture

```
├── backend/
│   ├── main.py                     # FastAPI app, 4 endpoints
│   ├── services/
│   │   ├── provider_selector.py    # Registry + normalised dispatch
│   │   ├── icu_service.py          # ICU transforms, LANGUAGE_MAP
│   │   ├── open_source_service.py  # python-transliterate
│   │   ├── argos_service.py        # Argos Translate adapter
│   │   ├── libretranslate_service.py
│   │   └── mock_service.py         # Workflow validation
│   ├── scripts/
│   │   ├── discover_icu_transliterators.py  # Enumerate ICU transforms
│   │   └── validate_icu_transliteration.py  # Correctness harness
│   └── tests/test_api_endpoints.py
├── frontend/                       # Static widget (no build step)
├── Dockerfile.backend              # Bundles native ICU
└── docker-compose.yml              # backend :8000 + frontend :3000
```

Every provider returns a normalised shape via `_normalize_result()`, so callers can swap
backends without changing response handling.

## API

| Endpoint | Method | Description |
|---|---|---|
| `/` | GET | Health check |
| `/providers` | GET | List providers with capability metadata |
| `/supported-languages/{provider}` | GET | Languages for a given provider |
| `/transliterate/batch` | POST | Transliterate multiple strings in one call |

```bash
curl -X POST http://localhost:8000/transliterate/batch \
  -H "Content-Type: application/json" \
  -d '{"texts": ["namaste"], "language": "Hindi", "provider": "icu"}'
```

Interactive docs at `http://localhost:8000/docs`.

## Quick Start

**Docker (recommended — native ICU is preinstalled):**

```bash
cp .env.example .env
docker compose up --build
```

Backend → `http://localhost:8000` · Frontend → `http://localhost:3000`

**Local:**

```bash
cp .env.example .env
pip install -r backend/requirements.txt      # PyICU needs native ICU present
uvicorn backend.main:app --reload
```

> On Windows, PyICU requires prebuilt ICU binaries. Docker is strongly preferred.

## Configuration

All settings come from `.env` (copy from `.env.example`); no secrets are committed.

| Variable | Default | Purpose |
|---|---|---|
| `BACKEND_PORT` | `8000` | API port |
| `FRONTEND_PORT` | `3000` | Static frontend port |
| `LIBRETRANSLATE_API_URL` | *(empty)* | Enables the LibreTranslate provider |
| `LIBRETRANSLATE_API_KEY` | *(empty)* | Optional LibreTranslate key |
| `LOG_LEVEL` | `INFO` | Log verbosity |

## Testing

```bash
pytest backend/tests/                                  # API tests
python backend/scripts/validate_icu_transliteration.py # Per-language correctness
python backend/scripts/discover_icu_transliterators.py # Enumerate ICU transforms
```

## Tech Stack

**FastAPI** · **PyICU** · **Uvicorn** · **Docker Compose** · **pytest** · vanilla JS frontend

## Notes

- The provider registry is the extension point — add a service module and one `PROVIDERS` entry.
- `is_true_transliteration` is deliberately part of the public API response: consumers should be
  able to tell a real transliteration from a translation fallback.
