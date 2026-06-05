LANGUAGE_MAP = {
    "Japanese": "ja",
    "Tamil": "ta",
    "Hindi": "hi",
    "Russian": "ru",
    "Greek": "el",
    "Arabic": "ar",
}

try:
    from argostranslate import translate
    from argostranslate import package
    ARGOS_AVAILABLE = True
except ImportError:
    translate = None
    package = None
    ARGOS_AVAILABLE = False


def _get_installed_target_languages():
    if not ARGOS_AVAILABLE or package is None:
        return []

    installed_targets = []
    for pkg in package.get_installed_packages():
        desc = str(pkg)
        if not desc.startswith("English"):
            continue

        target = None
        if "->" in desc:
            _, target = desc.split("->", 1)
        elif "→" in desc:
            _, target = desc.split("→", 1)

        if target:
            installed_targets.append(target.strip())

    return installed_targets


def get_supported_languages():
    if not ARGOS_AVAILABLE:
        return []

    installed_targets = _get_installed_target_languages()
    return [language for language in LANGUAGE_MAP.keys() if language in installed_targets]


def transliterate_text(text: str, language: str):
    target_code = LANGUAGE_MAP.get(language)

    if not target_code:
        return {
            "success": False,
            "transliterated": text,
            "message": f"{language} is not supported by the Argos Translate candidate.",
            "is_true_transliteration": False
        }

    if not ARGOS_AVAILABLE:
        return {
            "success": False,
            "transliterated": text,
            "message": "Argos Translate is not installed in the current backend environment. Argos requires downloaded translation models and is translation-focused.",
            "is_true_transliteration": False
        }

    installed_targets = _get_installed_target_languages()
    if language not in installed_targets:
        return {
            "success": False,
            "transliterated": text,
            "message": f"Argos Translate model for {language} is not installed. Install the matching English -> {language} package to use this language.",
            "is_true_transliteration": False
        }

    try:
        translation = translate.translate(text, "en", target_code)
        if not translation:
            raise RuntimeError("Argos returned an empty translation result")

        return {
            "success": True,
            "transliterated": translation,
            "message": "Argos Translate returned a translation-focused comparison result. This is not true pronunciation-based transliteration.",
            "is_true_transliteration": False
        }
    except Exception as e:
        return {
            "success": False,
            "transliterated": text,
            "message": f"Argos Translate execution failed: {e}. Argos is translation-focused and may require downloaded models.",
            "is_true_transliteration": False
        }
