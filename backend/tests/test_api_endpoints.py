#!/usr/bin/env python3
"""
Backend API Endpoint Testing

Tests all ICU-related endpoints to ensure proper integration.
Can be run from host machine or inside Docker container.

Usage:
    python test_api_endpoints.py [base_url]
    
Examples:
    python test_api_endpoints.py http://localhost:8000
    python test_api_endpoints.py http://backend:8000  # From inside Docker
"""

import sys
import json
import time
from typing import Dict, Any, Optional

# Try to import requests, fallback to urllib
try:
    import requests
    REQUESTS_AVAILABLE = True
except ImportError:
    REQUESTS_AVAILABLE = False
    import urllib.request
    import urllib.error


def make_request(url: str, method: str = "GET", data: Optional[Dict] = None) -> Dict[str, Any]:
    """Make HTTP request (requests or urllib fallback)"""
    
    if REQUESTS_AVAILABLE:
        try:
            if method == "GET":
                response = requests.get(url, timeout=10)
            elif method == "POST":
                response = requests.post(url, json=data, timeout=10)
            else:
                return {"error": f"Unknown method: {method}"}
            
            if response.status_code == 200:
                return response.json()
            else:
                return {"error": f"HTTP {response.status_code}: {response.text}"}
        except Exception as e:
            return {"error": str(e)}
    else:
        try:
            if method == "GET":
                with urllib.request.urlopen(url, timeout=10) as response:
                    return json.loads(response.read().decode())
            elif method == "POST":
                req = urllib.request.Request(
                    url,
                    data=json.dumps(data).encode(),
                    headers={"Content-Type": "application/json"}
                )
                with urllib.request.urlopen(req, timeout=10) as response:
                    return json.loads(response.read().decode())
        except Exception as e:
            return {"error": str(e)}


def test_api(base_url: str):
    """Run comprehensive API tests"""
    
    print("="*80)
    print("ICU/PyICU BACKEND API TESTING")
    print("="*80)
    print()
    print(f"Base URL: {base_url}")
    print()
    
    # Test 1: Health check
    print("TEST 1: Health Check (GET /)")
    print("-" * 80)
    try:
        response = make_request(f"{base_url}/")
        if "success" in response and response["success"]:
            print("✓ Backend is running")
            print(f"  Message: {response.get('message', 'N/A')}")
        else:
            print("✗ Backend returned non-success response")
            print(f"  Response: {response}")
    except Exception as e:
        print(f"✗ Failed to reach backend: {e}")
        print(f"  Make sure backend is running on {base_url}")
        return False
    print()
    
    # Test 2: Get all providers
    print("TEST 2: Get All Providers (GET /providers)")
    print("-" * 80)
    response = make_request(f"{base_url}/providers")
    
    if "error" in response:
        print(f"✗ Error: {response['error']}")
    else:
        providers = response.get("providers", [])
        icu_found = False
        
        print(f"✓ Found {len(providers)} providers:")
        for provider in providers:
            key = provider.get("key", "unknown")
            name = provider.get("name", "unknown")
            is_icu = key == "icu"
            status = "✓ ICU" if is_icu else "  "
            print(f"  {status} {key:25} - {name}")
            if is_icu:
                icu_found = True
        
        if icu_found:
            print()
            print("✓ ICU provider found in provider list")
        else:
            print()
            print("✗ ICU provider NOT found in provider list")
            print("  This might indicate ICU module failed to load")
    print()
    
    # Test 3: Get supported languages for ICU
    print("TEST 3: Get Supported Languages (GET /supported-languages/icu)")
    print("-" * 80)
    response = make_request(f"{base_url}/supported-languages/icu")
    
    if "error" in response:
        print(f"✗ Error: {response['error']}")
    else:
        languages = response.get("languages", [])
        status = response.get("status", {})
        executable = status.get("executable", False)
        
        if executable:
            print(f"✓ ICU provider is EXECUTABLE")
        else:
            print(f"✗ ICU provider is NOT executable")
            print(f"  Message: {status.get('message', 'No message')}")
        
        print(f"✓ Supported languages: {len(languages)}")
        if languages:
            for lang in sorted(languages):
                print(f"    • {lang}")
        else:
            print("    (No languages supported)")
        
        print()
        print("Provider Status:")
        print(f"  Executable:           {executable}")
        print(f"  Type:                 {status.get('provider_type', 'N/A')}")
        print(f"  True Transliteration: {status.get('is_true_transliteration', False)}")
        print(f"  Message:              {status.get('message', 'N/A')}")
    print()
    
    # Test 4: Transliteration batch test
    print("TEST 4: Transliterate Batch (POST /transliterate/batch)")
    print("-" * 80)
    
    test_cases = [
        {"texts": ["Home", "Lead", "Outstanding"], "language": "Japanese", "provider": "icu"},
        {"texts": ["Dashboard", "Checkout"], "language": "Russian", "provider": "icu"},
        {"texts": ["Payment"], "language": "Greek", "provider": "icu"},
        {"texts": ["Account"], "language": "Armenian", "provider": "icu"},
        {"texts": ["Profile"], "language": "Georgian", "provider": "icu"},
    ]
    
    all_passed = True
    
    for test_case in test_cases:
        language = test_case["language"]
        texts = test_case["texts"]
        provider = test_case["provider"]
        
        print(f"\nTransliterating to {language}:")
        print(f"  Input: {', '.join(texts)}")
        
        response = make_request(
            f"{base_url}/transliterate/batch",
            method="POST",
            data=test_case
        )
        
        if "error" in response:
            print(f"  ✗ Error: {response['error']}")
            all_passed = False
        else:
            if response.get("success"):
                results = response.get("results", [])
                print(f"  ✓ Success")
                for i, result in enumerate(results):
                    if result.get("success"):
                        original = result.get("original", "?")
                        transliterated = result.get("transliterated", "?")
                        print(f"    • {original} → {transliterated}")
                    else:
                        original = result.get("original", "?")
                        message = result.get("message", "Unknown error")
                        print(f"    ✗ {original} - {message}")
                        all_passed = False
            else:
                print(f"  ✗ Response success=false")
                print(f"    Message: {response.get('message', 'No message')}")
                all_passed = False
    
    print()
    print()
    
    # Test 5: Unsupported language
    print("TEST 5: Error Handling - Unsupported Language")
    print("-" * 80)
    response = make_request(
        f"{base_url}/transliterate/batch",
        method="POST",
        data={
            "texts": ["Test"],
            "language": "NonexistentLanguage",
            "provider": "icu"
        }
    )
    
    if response.get("results") and len(response["results"]) > 0:
        result = response["results"][0]
        if not result.get("success"):
            print("✓ Properly handled unsupported language")
            print(f"  Message: {result.get('message', 'N/A')}")
        else:
            print("✗ Should have failed for unsupported language")
    print()
    print()
    
    # Summary
    print("="*80)
    print("API TESTING SUMMARY")
    print("="*80)
    print()
    
    if all_passed:
        print("✓ All transliteration tests PASSED")
        print()
        print("ICU provider is fully integrated and working correctly!")
    else:
        print("⚠ Some tests had issues - check output above")
        print()
        print("Possible causes:")
        print("  • Language not supported by ICU installation")
        print("  • PyICU not installed in backend")
        print("  • ICU transliterators not available in this ICU version")
    
    print()


def main():
    """Main entry point"""
    
    if len(sys.argv) > 1:
        base_url = sys.argv[1]
    else:
        base_url = "http://localhost:8000"
    
    # Remove trailing slash
    base_url = base_url.rstrip("/")
    
    try:
        test_api(base_url)
    except KeyboardInterrupt:
        print("\n\nTest interrupted by user")
        sys.exit(1)


if __name__ == "__main__":
    main()
