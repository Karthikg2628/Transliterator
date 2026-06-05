LANGUAGE_MAP = {
    "Russian": "ru",
    "Ukrainian": "uk",
    "Greek": "el",
    "Armenian": "hy",
    "Georgian": "ka",
    "Bulgarian": "bg",
}

try:
    from transliterate import translit
    TRANSLITERATE_AVAILABLE = True
except ImportError:
    translit = None
    TRANSLITERATE_AVAILABLE = False


def get_supported_languages():
    return list(LANGUAGE_MAP.keys())


def transliterate_text(text: str, language: str):
    lang_code = LANGUAGE_MAP.get(language)

    if not lang_code:
        return {
            "success": False,
            "transliterated": text,
            "message": f"{language} is not supported by python-transliterate.",
            "is_true_transliteration": False
        }

    if not TRANSLITERATE_AVAILABLE:
        return {
            "success": False,
            "transliterated": text,
            "message": "python-transliterate is not installed in the current environment.",
            "is_true_transliteration": False
        }

    try:
        output = translit(text, lang_code, reversed=False)

        return {
            "success": True,
            "transliterated": output,
            "message": "Real transliteration completed using python-transliterate.",
            "is_true_transliteration": True
        }
    except Exception as e:
        return {
            "success": False,
            "transliterated": text,
            "message": f"python-transliterate failed: {e}",
            "is_true_transliteration": False
        }
