try:
    import importlib
    icu = importlib.import_module("icu")
    Transliterator = icu.Transliterator
    ICU_AVAILABLE = True
except ImportError:
    Transliterator = None
    ICU_AVAILABLE = False

LANGUAGE_MAP = {
    "Russian": "Latin-Cyrillic",
    "Ukrainian": "Latin-Cyrillic",
    "Greek": "Latin-Greek",
    "Armenian": "Latin-Armenian",
    "Georgian": "Latin-Georgian",
    "Bulgarian": "Latin-Cyrillic",
}


def get_supported_languages():
    if not ICU_AVAILABLE:
        return []

    return list(LANGUAGE_MAP.keys())


def transliterate_text(text: str, language: str):
    transform_id = LANGUAGE_MAP.get(language)

    if not transform_id:
        return {
            "success": False,
            "transliterated": text,
            "message": f"{language} is not supported by ICU/PyICU candidate.",
            "is_true_transliteration": False
        }

    if not ICU_AVAILABLE:
        return {
            "success": False,
            "transliterated": text,
            "message": "PyICU is not available in the current Windows environment due to native ICU dependency setup.",
            "is_true_transliteration": False
        }

    try:
        transliterator = Transliterator.createInstance(transform_id)
        if transliterator is None:
            raise RuntimeError(f"ICU transliterator '{transform_id}' is not available")

        output = transliterator.transliterate(text)
        return {
            "success": True,
            "transliterated": output,
            "message": "ICU/PyICU returned a transliteration result.",
            "is_true_transliteration": True
        }
    except Exception as e:
        return {
            "success": False,
            "transliterated": text,
            "message": f"ICU/PyICU execution failed: {e}. This candidate may require native setup.",
            "is_true_transliteration": False
        }
