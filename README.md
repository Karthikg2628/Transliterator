# Dynamic Transliteration POC

## Overview

This repository is a proof-of-concept for a multi-provider dynamic transliteration system. The app combines a FastAPI backend with a static frontend widget that can apply transliteration or comparison outputs across page text.

The system is built around provider adapters, allowing different candidate services to be selected at runtime and used to transform text.

---

## Repository Structure

- `backend/`
  - `main.py` — FastAPI application and public REST API
  - `requirements.txt` — backend dependency list
  - `services/` — provider adapters and orchestration logic
- `frontend/`
  - `index.html` — static page and page content sample
  - `script.js` — widget creation, provider selection, page scanning, and batch transliteration logic

---

## Key Concepts

### Provider adapter pattern

The backend is structured so that each transliteration candidate is a provider module with a shared interface:
- `get_supported_languages()`
- `transliterate_text(text, language)`

This makes it easy to add or replace provider implementations while keeping the API and frontend stable.

### Normalized results

Provider outputs are normalized in `backend/services/provider_selector.py` so all responses expose the same fields:
- `success`
- `original`
- `transliterated`
- `message`
- `provider`
- `provider_name`
- `provider_type`
- `is_true_transliteration`

This allows the frontend to render results consistently across providers.

---

## Backend Architecture

### `backend/main.py`

This file implements the public API:
- `GET /` — health/status check
- `GET /providers` — returns metadata for all providers
- `GET /supported-languages/{provider}` — returns language support and provider status
- `POST /transliterate/batch` — runs batch transliteration for page text

### `backend/services/provider_selector.py`

This is the orchestration layer. It:
- defines provider metadata
- routes language and transliteration requests to the proper provider
- exposes provider support and runtime status
- normalizes provider results

### Provider modules

#### `backend/services/mock_service.py`
- Purpose: workflow validation
- Supported languages: Japanese, Tamil, Hindi, Russian, Greek, Arabic
- Output: fake transliteration string
- Real transliteration: no

#### `backend/services/open_source_service.py`
- Purpose: real open-source transliteration
- Supported languages: Russian, Ukrainian, Greek, Armenian, Georgian, Bulgarian
- True transliteration: yes
- Uses: `transliterate` Python library

#### `backend/services/argos_service.py`
- Purpose: translation-focused comparison candidate
- Supported languages: Japanese, Tamil, Hindi, Russian, Greek, Arabic
- True transliteration: no
- Uses: `argostranslate`
- Notes: requires installed English→target translation models

#### `backend/services/libretranslate_service.py`
- Purpose: hosted translation comparison candidate
- Supported languages: Japanese, Tamil, Hindi, Russian, Greek, Arabic
- True transliteration: no
- Requires: `LIBRETRANSLATE_API_URL`
- Optional: `LIBRETRANSLATE_API_KEY`
- Notes: hosted endpoint may require a paid API key; anonymous fallback is not assumed

#### `backend/services/icu_service.py`
- Purpose: native ICU transliteration adapter
- Supported languages: Russian, Ukrainian, Greek, Armenian, Georgian, Bulgarian
- True transliteration: yes
- Requires: `PyICU`/native ICU support
- Notes: currently unavailable in this Windows environment due to missing native dependencies

---

## Frontend Architecture

### `frontend/index.html`
- Provides sample page content and the provider summary card
- Contains two example `Checkout` buttons and page sections
- Serves the static `script.js` widget

### `frontend/script.js`
- Builds a floating transliteration widget dynamically on page load
- Loads providers and languages from the backend
- Collects page text nodes for transliteration
- Excludes the widget, controls, labels, and provider cards from the scan
- Sends text to `POST /transliterate/batch`
- Applies returned transliteration results
- Displays provider summary and benchmark table
- Supports two output modes:
  - `replace`
  - `original → transliterated`

---

## Provider Categories

### Real transliteration candidates
- `python_transliterate`
- `icu` (when native ICU/PyICU is installed)

### Translation/comparison candidates
- `argos`
- `libretranslate`

### Workflow validation candidate
- `mock`

---

## Supported Languages and Current Status

| Provider | Languages | Count | True Transliteration | Executable Status |
|---|---|---|---|---|
| `mock` | Japanese, Tamil, Hindi, Russian, Greek, Arabic | 6 | No | Always available |
| `python_transliterate` | Russian, Ukrainian, Greek, Armenian, Georgian, Bulgarian | 6 | Yes | Available if `transliterate` installed |
| `argos` | Japanese, Tamil, Hindi, Russian, Greek, Arabic | 6 | No | Available if `argostranslate` + models installed |
| `libretranslate` | Japanese, Tamil, Hindi, Russian, Greek, Arabic | 6 | No | Available if `LIBRETRANSLATE_API_URL` configured |
| `icu` | Russian, Ukrainian, Greek, Armenian, Georgian, Bulgarian | 6 | Yes | Available if PyICU/native ICU installed |

---

## Configuration and Environment

### Required backend dependencies
- `transliterate`
- `argostranslate`
- `requests`
- `fastapi`
- `uvicorn`

### LibreTranslate configuration
To enable LibreTranslate, set these environment variables before running the backend:
- `LIBRETRANSLATE_API_URL` — required endpoint URL
- `LIBRETRANSLATE_API_KEY` — optional API key if the endpoint demands it

### ICU/PyICU
- This provider requires native ICU and PyICU
- On Windows, this currently requires extra native tooling and is not installed in this repo environment

---

## External Research Findings

### `PyICU` on Windows
- Installation fails without native ICU tools
- The build process expects `icu-config` / `pkg-config` and `ICU_VERSION`
- Therefore the ICU provider is currently a candidate adapter rather than a working endpoint in this environment

### LibreTranslate hosted behavior
- The public hosted LibreTranslate endpoint now requires API key access
- Anonymous requests are rejected with a redirect to `portal.libretranslate.com`
- This repo now treats LibreTranslate as an explicitly configured provider rather than automatically usable

### Argos Translate
- Requires model packages for English→target translation
- The repository currently uses runtime checks to detect installed Argos target packages
- If a requested language model is missing, the code returns a clear message rather than failing silently

---

## How the System Works

### Runtime flow
1. Frontend loads and creates the transliteration widget
2. Widget fetches providers from `GET /providers`
3. User selects provider and language
4. Widget fetches supported languages and status from `GET /supported-languages/{provider}`
5. Widget scans page text nodes
6. User applies transliteration
7. Text is sent to `POST /transliterate/batch`
8. Backend routes text through the selected provider adapter
9. Normalized results are returned
10. Frontend updates the DOM with new text

### Safety
- The widget intentionally skips its own UI and provider panel text
- Page controls such as buttons are included if they are part of the page content

---

## Current Limitations

- `libretranslate` needs explicit API URL and may need a key
- `icu` is disabled until PyICU/native ICU is installed
- `python_transliterate` is limited to 6 supported languages
- `argos` is translation-based and not pronunciation transliteration

---

## Recommended Next Steps

- Add a dedicated `README` section in the backend or frontend for provider setup
- Create a `.env` loader for LibreTranslate config
- Add runtime warnings for missing provider dependencies
- Consider adding a true transliteration-only provider if higher coverage is needed
- Document the benchmark table values and how they are intended to be interpreted

---

## Running the Project

From the project root:

```bash
cd backend
python -m uvicorn main:app --reload --port 8000
```

Then open `frontend/index.html` in a browser, or serve it from a local static server.

---

## Notes

This README is written as a project report, documenting the codebase internals, runtime behavior, provider categories, external research, and current environment constraints. It is intended to help explain the system to stakeholders, teammates, or mentors.
#   T r a n s l i t e r a t o r -  
 #   T r a n s l i t e r a t o r  
 