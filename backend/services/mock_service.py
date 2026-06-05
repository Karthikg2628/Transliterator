def get_supported_languages():
    return ["Japanese", "Tamil", "Hindi", "Russian", "Greek", "Arabic"]


def transliterate_text(text: str, language: str):
    return {
        "success": True,
        "transliterated": f"[MOCK] {text}",
        "message": "Mock provider working for workflow validation. This is a workflow validation candidate, not a real transliteration engine.",
        "is_true_transliteration": False
    }
