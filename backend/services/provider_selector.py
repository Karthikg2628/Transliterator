import os

from backend.services import mock_service
from backend.services import open_source_service
from backend.services import argos_service
from backend.services import libretranslate_service
from backend.services import icu_service


PROVIDERS = {
    "mock": {
        "name": "Mock Provider",
        "type": "workflow-validation",
        "is_true_transliteration": False,
        "description": "Validates widget and page replacement workflow."
    },
    "python_transliterate": {
        "name": "Python Transliterate",
        "type": "real-open-source-transliteration",
        "is_true_transliteration": True,
        "description": "Real open-source transliteration provider with limited language coverage."
    },
    "argos": {
        "name": "Argos Translate",
        "type": "comparison-candidate",
        "is_true_transliteration": False,
        "description": "Executable comparison candidate. Translation-focused."
    },
    "libretranslate": {
        "name": "LibreTranslate",
        "type": "comparison-candidate",
        "is_true_transliteration": False,
        "description": "Executable comparison candidate. Translation-focused."
    },
    "icu": {
        "name": "ICU / PyICU",
        "type": "transliteration-candidate-adapter",
        "is_true_transliteration": True,
        "description": "Strong transliteration candidate, but PyICU setup may require native ICU/PyICU configuration on Windows."
    }
}


def get_all_providers():
    return [{"key": key, **value} for key, value in PROVIDERS.items()]


def _normalize_result(result: dict, text: str, provider: str):
    provider_meta = PROVIDERS.get(provider, {})

    normalized = {
        "success": result.get("success", False),
        "original": text,
        "transliterated": result.get("transliterated", text),
        "message": result.get("message", ""),
        "provider": provider,
        "provider_name": provider_meta.get("name", provider),
        "provider_type": provider_meta.get("type", "unknown"),
        "is_true_transliteration": result.get(
            "is_true_transliteration",
            provider_meta.get("is_true_transliteration", False)
        )
    }

    normalized.update(result)
    normalized["provider"] = provider
    normalized["provider_name"] = provider_meta.get("name", provider)
    normalized["provider_type"] = provider_meta.get("type", "unknown")
    normalized["is_true_transliteration"] = normalized.get(
        "is_true_transliteration",
        provider_meta.get("is_true_transliteration", False)
    )

    return normalized


def get_supported_languages(provider: str):
    if provider == "mock":
        return mock_service.get_supported_languages()

    if provider == "python_transliterate":
        return open_source_service.get_supported_languages()

    if provider == "argos":
        return argos_service.get_supported_languages()

    if provider == "libretranslate":
        return libretranslate_service.get_supported_languages()

    if provider == "icu":
        return icu_service.get_supported_languages()

    return []


def transliterate_with_provider(text: str, language: str, provider: str):
    if provider == "mock":
        result = mock_service.transliterate_text(text, language)
    elif provider == "python_transliterate":
        result = open_source_service.transliterate_text(text, language)
    elif provider == "argos":
        result = argos_service.transliterate_text(text, language)
    elif provider == "libretranslate":
        result = libretranslate_service.transliterate_text(text, language)
    elif provider == "icu":
        result = icu_service.transliterate_text(text, language)
    else:
        result = {
            "success": False,
            "transliterated": text,
            "message": "Unknown provider"
        }

    return _normalize_result(result, text, provider)


def get_provider_status(provider: str):
    if provider == "python_transliterate":
        is_available = getattr(open_source_service, "TRANSLITERATE_AVAILABLE", False)
        return {
            "executable": is_available,
            "provider_type": PROVIDERS[provider]["type"],
            "is_true_transliteration": is_available,
            "message": "Real open-source transliteration provider is available." if is_available else "python-transliterate is not installed in the current environment."
        }

    if provider == "mock":
        return {
            "executable": True,
            "provider_type": PROVIDERS[provider]["type"],
            "is_true_transliteration": PROVIDERS[provider]["is_true_transliteration"],
            "message": "Workflow validation mock provider is available."
        }

    if provider == "argos":
        is_available = getattr(argos_service, "ARGOS_AVAILABLE", False)
        return {
            "executable": is_available,
            "provider_type": PROVIDERS[provider]["type"],
            "is_true_transliteration": PROVIDERS[provider]["is_true_transliteration"],
            "message": "Argos Translate is installed and may run if models are present." if is_available else "Argos Translate is not installed in the current environment."
        }

    if provider == "libretranslate":
        api_url = os.environ.get("LIBRETRANSLATE_API_URL", "").strip()
        api_key = os.environ.get("LIBRETRANSLATE_API_KEY", "").strip()
        executable = bool(api_url) and getattr(libretranslate_service, "requests", None) is not None
        if not api_url:
            message = "LibreTranslate is not configured. Set LIBRETRANSLATE_API_URL."
        elif not getattr(libretranslate_service, "requests", None):
            message = "Requests is not installed, so LibreTranslate cannot be used."
        elif api_key:
            message = "LibreTranslate API is configured with an API key."
        else:
            message = "LibreTranslate API URL is configured. Set LIBRETRANSLATE_API_KEY if the endpoint requires one."
        return {
            "executable": executable,
            "provider_type": PROVIDERS[provider]["type"],
            "is_true_transliteration": PROVIDERS[provider]["is_true_transliteration"],
            "message": message
        }

    if provider == "icu":
        is_available = getattr(icu_service, "ICU_AVAILABLE", False)
        return {
            "executable": is_available,
            "provider_type": PROVIDERS[provider]["type"],
            "is_true_transliteration": is_available,
            "message": "PyICU is available in the current environment." if is_available else "PyICU is not available on this Windows system because native ICU/PyICU dependencies are not installed."
        }

    return {
        "executable": False,
        "message": "Unknown provider"
    }