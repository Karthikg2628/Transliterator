import json
import os

LANGUAGE_MAP = {
    "Japanese": "ja",
    "Tamil": "ta",
    "Hindi": "hi",
    "Russian": "ru",
    "Greek": "el",
    "Arabic": "ar",
}

try:
    import requests
except ImportError:
    requests = None


def get_supported_languages():
    api_url = os.environ.get("LIBRETRANSLATE_API_URL", "").strip()
    if not requests or not api_url:
        return []
    return list(LANGUAGE_MAP.keys())


def transliterate_text(text: str, language: str):
    target_code = LANGUAGE_MAP.get(language)
    if not target_code:
        return {
            "success": False,
            "transliterated": text,
            "message": f"{language} is not supported by the LibreTranslate candidate.",
            "is_true_transliteration": False
        }

    api_url = os.environ.get("LIBRETRANSLATE_API_URL", "").strip()
    api_key = os.environ.get("LIBRETRANSLATE_API_KEY", "").strip()
    if not api_url:
        return {
            "success": False,
            "transliterated": text,
            "message": "LibreTranslate is not configured. Set LIBRETRANSLATE_API_URL and, if required, LIBRETRANSLATE_API_KEY.",
            "is_true_transliteration": False
        }

    endpoint = api_url.rstrip("/") + "/translate"
    payload = {
        "q": text,
        "source": "en",
        "target": target_code,
        "format": "text"
    }
    if api_key:
        payload["api_key"] = api_key

    try:
        if requests is not None:
            response = requests.post(endpoint, json=payload, timeout=10)
            response.raise_for_status()
            data = response.json()
        else:
            from urllib.request import Request, urlopen
            req = Request(
                endpoint,
                data=json.dumps(payload).encode("utf-8"),
                headers={"Content-Type": "application/json"}
            )
            with urlopen(req, timeout=10) as response:
                data = json.loads(response.read().decode("utf-8"))

        translated_text = data.get("translatedText") or data.get("result")
        if not translated_text:
            raise ValueError("LibreTranslate did not return a translatedText field")

        return {
            "success": True,
            "transliterated": translated_text,
            "message": "LibreTranslate returned a translation-focused comparison result. This is not pronunciation-based transliteration.",
            "is_true_transliteration": False
        }
    except Exception as e:
        return {
            "success": False,
            "transliterated": text,
            "message": f"LibreTranslate request failed: {e}. Ensure LIBRETRANSLATE_API_URL and LIBRETRANSLATE_API_KEY (if required) are configured and reachable.",
            "is_true_transliteration": False
        }
