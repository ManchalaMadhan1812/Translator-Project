import pycountry
from html import unescape
from django.shortcuts import render
from urllib.parse import quote
from urllib.request import urlopen
import json

LANGUAGES = {
    language.name: language.alpha_2
    for language in pycountry.languages
    if hasattr(language, "alpha_2")
}
LANGUAGES = dict(sorted(LANGUAGES.items()))
LANGUAGES = {"English": "en", **LANGUAGES}

PHRASES = {
    ("en", "es"): {"hello": "hola", "good morning": "buenos días", "thank you": "gracias"},
    ("en", "fr"): {"hello": "bonjour", "good morning": "bonjour", "thank you": "merci"},
    ("en", "de"): {"hello": "hallo", "good morning": "guten Morgen", "thank you": "danke"},
    ("en", "ja"): {"hello": "こんにちは", "good morning": "おはようございます", "thank you": "ありがとう"},
    ("en", "it"): {"hello": "ciao", "good morning": "buongiorno", "thank you": "grazie"},
    ("en", "pt"): {"hello": "olá", "good morning": "bom dia", "thank you": "obrigado"},
    ("en", "ko"): {"hello": "안녕하세요", "good morning": "좋은 아침이에요", "thank you": "감사합니다"},
    ("en", "zh"): {"hello": "你好", "good morning": "早上好", "thank you": "谢谢"},
    ("en", "ar"): {"hello": "مرحبا", "good morning": "صباح الخير", "thank you": "شكرا"},
    ("en", "sa"): {"hello": "नमस्ते", "good morning": "सुप्रभातम्", "thank you": "धन्यवादः"},
    ("en", "te"): {"hello": "హలో", "good morning": "శుభోదయం", "thank you": "ధన్యవాదాలు", "how are you?": "ఎలా ఉన్నారు?", "how are u?": "ఎలా ఉన్నారు?"},
}


def translate_text(text, source, target):
    if not text.strip() or source == target:
        return text
    normalized_text = text.strip().lower()
    phrase_map = PHRASES.get((source, target), {})
    translated = phrase_map.get(normalized_text)
    if translated:
        return translated

    # Use English phrase keys as a pivot for the offline dictionary.
    english_phrase = normalized_text
    if source != "en":
        english_phrase = next(
            (
                phrase
                for phrase, translated_phrase in PHRASES.get(("en", source), {}).items()
                if translated_phrase.lower() == normalized_text
            ),
            "",
        )
    if english_phrase and target == "en":
        return english_phrase
    translated = PHRASES.get(("en", target), {}).get(english_phrase)
    if translated:
        return translated
    translated = translate_with_provider(text.strip(), source, target)
    if translated:
        return translated
    return "Translation unavailable for this language pair right now."


def translate_with_provider(text, source, target):
    """Use MyMemory for text not covered by the offline phrase dictionary."""
    try:
        url = (
            "https://api.mymemory.translated.net/get?q="
            f"{quote(text)}&langpair={quote(source)}|{quote(target)}"
        )
        with urlopen(url, timeout=5) as response:
            payload = json.loads(response.read().decode("utf-8"))
        if payload.get("responseStatus") == 200:
            result = unescape(payload.get("responseData", {}).get("translatedText", "")).strip()
            if result and result.upper() != "PLEASE SELECT TWO DISTINCT LANGUAGES":
                if result.casefold() == text.casefold():
                    return ""
                return result
    except (OSError, ValueError, json.JSONDecodeError):
        pass
    return ""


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