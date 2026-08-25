from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

from backend.services.provider_selector import (
    get_all_providers,
    get_supported_languages,
    transliterate_with_provider,
    get_provider_status,
)


app = FastAPI(title="Dynamic Transliteration Multi-Provider POC")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class BatchTransliterationRequest(BaseModel):
    texts: list[str]
    language: str
    provider: str


@app.get("/")
def home():
    return {
        "success": True,
        "message": "Dynamic Transliteration Multi-Provider Backend Running"
    }


@app.get("/providers")
def providers():
    return {
        "success": True,
        "providers": get_all_providers()
    }


@app.get("/supported-languages/{provider}")
def supported_languages(provider: str):
    return {
        "success": True,
        "provider": provider,
        "languages": get_supported_languages(provider),
        "status": get_provider_status(provider)
    }


@app.post("/transliterate/batch")
def transliterate_batch(data: BatchTransliterationRequest):
    print(f"[API] Batch request received: provider={data.provider}, language={data.language}, texts={data.texts}")
    results = []

    for text in data.texts:
        result = transliterate_with_provider(
            text=text,
            language=data.language,
            provider=data.provider
        )

        results.append(result)

    return {
        "success": True,
        "provider": data.provider,
        "language": data.language,
        "status": get_provider_status(data.provider),
        "results": results
    }