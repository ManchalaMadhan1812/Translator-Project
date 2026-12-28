import pycountry
import json
import requests
from django.shortcuts import render

LANGUAGES = {
    language.name: language.alpha_2
    for language in pycountry.languages
    if hasattr(language, "alpha_2")
}
LANGUAGES = dict(sorted(LANGUAGES.items()))
LANGUAGES = {"English": "en", **LANGUAGES}


def translate_text(text, source, target):
    if not text.strip() or source == target:
        return text
    try:
        response = requests.get(
            "https://api.mymemory.translated.net/get",
            params={"q": text.strip(), "langpair": f"{source}|{target}"},
            timeout=10,
        )
        payload = response.json()
        if payload.get("responseStatus") == 200:
            result = payload.get("responseData", {}).get("translatedText", "").strip()
            if result and result.upper() != "PLEASE SELECT TWO DISTINCT LANGUAGES":
                return result
    except Exception:
        pass
    return "Translation unavailable for this language pair right now."


def home(request):
    source = request.POST.get("source", "en")
    target = request.POST.get("target", "es")
    source_text = request.POST.get("source_text", "")
    translated_text = translate_text(source_text, source, target) if request.method == "POST" else ""
    return render(
        request,
        "core/home.html",
        {
            "languages": LANGUAGES,
            "source": source,
            "target": target,
            "source_text": source_text,
            "translated_text": translated_text,
        },
    )


def password_reset_page(request):
    return render(request, "core/password_reset.html")