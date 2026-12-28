import pycountry
from django.shortcuts import render
from deep_translator import GoogleTranslator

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
        translated = GoogleTranslator(source=source, target=target).translate(text.strip())
        return translated if translated else text
    except Exception:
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