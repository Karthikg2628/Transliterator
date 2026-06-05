CANDIDATE_STATUS = {
    "icu": {
        "name": "ICU / PyICU",
        "status": "Not executable in current Windows POC",
        "reason": "PyICU installation failed due to native ICU/pkg-config dependency requirement on Windows.",
        "supported_languages": [],
        "recommendation": "Can be tested later using Linux/Docker environment."
    },
    "libretranslate": {
        "name": "LibreTranslate / Argos",
        "status": "Not suitable for this pronunciation-based requirement",
        "reason": "These tools are primarily meaning-based translation engines, not pronunciation-preserving transliteration engines.",
        "supported_languages": [],
        "recommendation": "Documented as unsuitable for current requirement."
    }
}


def get_candidate_status(provider: str):
    return CANDIDATE_STATUS.get(provider)