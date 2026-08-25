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


def _ensure_model_installed(target_code: str) -> bool:
    if not ARGOS_AVAILABLE or package is None:
        return False
    
    # Check if already installed
    try:
        installed_pkgs = package.get_installed_packages()
        for pkg in installed_pkgs:
            desc = str(pkg)
            # Match English -> target_code
            if (pkg.from_code == "en" and pkg.to_code == target_code) or \
               (desc.startswith("English") and f"-> {target_code}" in desc) or \
               (desc.startswith("English") and f"→ {target_code}" in desc):
                return True
    except Exception:
        pass
            
    # Try to download and install
    try:
        print(f"Downloading Argos package for en -> {target_code}...")
        package.update_package_index()
        available_packages = package.get_available_packages()
        matching_packages = [
            pkg for pkg in available_packages
            if pkg.from_code == "en" and pkg.to_code == target_code
        ]
        if not matching_packages:
            print(f"No Argos package found for en -> {target_code}")
            return False
            
        pkg_to_install = matching_packages[0]
        download_path = pkg_to_install.download()
        package.install_from_path(download_path)
        print(f"Successfully installed Argos package for en -> {target_code}")
        return True
    except Exception as e:
        print(f"Failed to install Argos package for en -> {target_code}: {e}")
        return False


def get_supported_languages():
    # Always expose mapped languages, so they show in the dropdown.
    # We will dynamically install packages if missing.
    return list(LANGUAGE_MAP.keys())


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

    # Ensure model is installed
    if not _ensure_model_installed(target_code):
        return {
            "success": False,
            "transliterated": text,
            "message": f"Argos Translate model for {language} (en -> {target_code}) is not installed and could not be downloaded automatically.",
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
