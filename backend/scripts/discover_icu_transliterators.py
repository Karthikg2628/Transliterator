#!/usr/bin/env python3
"""
ICU Transliterator Discovery Script

Discovers and validates all available ICU transliteration rules.
Runs inside Docker container with PyICU installed.

Usage:
    python discover_icu_transliterators.py
"""

import sys
import json


def discover_transliterators():
    """Discover all available ICU transliterators"""
    
    # Try to import PyICU
    try:
        import icu
        print(f"✓ PyICU imported successfully")
        print(f"  PyICU Version: {icu.VERSION}")
        print(f"  ICU Version: {icu.ICU_VERSION}")
        print()
    except ImportError as e:
        print(f"✗ Failed to import PyICU: {e}")
        print("  Install PyICU with: pip install PyICU")
        sys.exit(1)
    
    # Get Transliterator class
    try:
        from icu import Transliterator
        print(f"✓ Transliterator class imported")
        print()
    except ImportError as e:
        print(f"✗ Failed to import Transliterator: {e}")
        sys.exit(1)
    
    # Define comprehensive set of transliteration candidates
    candidates = {
        # Latin <-> Cyrillic (Russian, Ukrainian, Serbian, Bulgarian)
        "Latin-Cyrillic": "Russian/Ukrainian/Bulgarian/Serbian",
        "Cyrillic-Latin": "Reverse Russian/Ukrainian/Bulgarian/Serbian",
        
        # Latin <-> Greek
        "Latin-Greek": "Greek",
        "Greek-Latin": "Reverse Greek",
        
        # Latin <-> Other European scripts
        "Latin-Armenian": "Armenian",
        "Armenian-Latin": "Reverse Armenian",
        "Latin-Georgian": "Georgian",
        "Georgian-Latin": "Reverse Georgian",
        
        # Latin <-> Middle Eastern/Arabic
        "Latin-Arabic": "Arabic",
        "Arabic-Latin": "Reverse Arabic",
        "Latin-Hebrew": "Hebrew",
        "Hebrew-Latin": "Reverse Hebrew",
        
        # Latin <-> East Asian (Japanese)
        "Latin-Hiragana": "Japanese (Hiragana)",
        "Hiragana-Latin": "Reverse Japanese (Hiragana)",
        "Latin-Katakana": "Japanese (Katakana)",
        "Katakana-Latin": "Reverse Japanese (Katakana)",
        
        # Latin <-> East Asian (Korean)
        "Latin-Hangul": "Korean",
        "Hangul-Latin": "Reverse Korean",
        
        # Latin <-> South Asian
        "Latin-Devanagari": "Hindi/Sanskrit",
        "Devanagari-Latin": "Reverse Hindi",
        "Latin-Tamil": "Tamil",
        "Tamil-Latin": "Reverse Tamil",
        "Latin-Telugu": "Telugu",
        "Telugu-Latin": "Reverse Telugu",
        "Latin-Kannada": "Kannada",
        "Kannada-Latin": "Reverse Kannada",
        "Latin-Malayalam": "Malayalam",
        "Malayalam-Latin": "Reverse Malayalam",
        "Latin-Gujarati": "Gujarati",
        "Gujarati-Latin": "Reverse Gujarati",
        
        # Latin <-> Southeast Asian
        "Latin-Thai": "Thai",
        "Thai-Latin": "Reverse Thai",
        "Latin-Lao": "Lao",
        "Lao-Latin": "Reverse Lao",
        "Latin-Khmer": "Khmer/Cambodian",
        "Khmer-Latin": "Reverse Khmer",
        
        # Hanzi/CJK (Limited support)
        "Latin-Han": "Chinese/Japanese Kanji (limited)",
        "Latin-Jamo": "Korean Jamo",
    }
    
    print("="*80)
    print("ICU TRANSLITERATOR DISCOVERY")
    print("="*80)
    print()
    
    available = {}
    unavailable = []
    
    print(f"Testing {len(candidates)} transliteration candidates...")
    print()
    
    for trans_id, description in sorted(candidates.items()):
        try:
            transliterator = Transliterator.createInstance(trans_id)
            if transliterator is not None:
                available[trans_id] = description
                print(f"✓ {trans_id:25} - {description}")
            else:
                unavailable.append((trans_id, description))
                print(f"✗ {trans_id:25} - {description} (None returned)")
        except Exception as e:
            unavailable.append((trans_id, description))
            error_msg = str(e)[:50]
            print(f"✗ {trans_id:25} - {description} ({error_msg}...)")
    
    print()
    print("="*80)
    print(f"SUMMARY: {len(available)}/{len(candidates)} transliterators available")
    print("="*80)
    print()
    
    # Test sample transliteration
    if available:
        print("SAMPLE TRANSLITERATION TESTS")
        print("-"*80)
        print()
        
        test_cases = [
            ("Latin-Cyrillic", "Hello World"),
            ("Latin-Greek", "Hello"),
            ("Latin-Hiragana", "Home"),
            ("Latin-Katakana", "Lead"),
            ("Latin-Armenian", "Outstanding"),
            ("Latin-Georgian", "Dashboard"),
            ("Latin-Arabic", "Checkout"),
            ("Latin-Hebrew", "Payment"),
            ("Latin-Hangul", "Account"),
        ]
        
        for trans_id, test_text in test_cases:
            if trans_id in available:
                try:
                    transliterator = Transliterator.createInstance(trans_id)
                    result = transliterator.transliterate(test_text)
                    print(f"[{trans_id}]")
                    print(f"  Input:  {test_text}")
                    print(f"  Output: {result}")
                    print()
                except Exception as e:
                    print(f"[{trans_id}] ERROR: {e}")
                    print()
    
    print()
    print("="*80)
    print("OUTPUT CONFIGURATION (For icu_service.py)")
    print("="*80)
    print()
    print("Add these to LANGUAGE_MAP in icu_service.py:")
    print()
    print("LANGUAGE_MAP = {")
    for trans_id, description in sorted(available.items()):
        lang_name = description.split("(")[0].strip()
        print(f'    "{lang_name}": "{trans_id}",  # {description}')
    print("}")
    print()
    
    return available, unavailable


if __name__ == "__main__":
    available, unavailable = discover_transliterators()
    print(f"\nDiscovery complete: {len(available)} available, {len(unavailable)} unavailable")
