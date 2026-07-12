"""Google Translate-integration – endast för enskilda ord."""

import os
import re

import httpx
from deep_translator import GoogleTranslator

from src.validation import is_single_word

SWAHILI_CODE = "sw"
SWEDISH_CODE = "sv"
GOOGLE_TRANSLATE_URL = "https://translation.googleapis.com/language/translate/v2"

# Språkkoder och visningsnamn per sökriktning
DIRECTION_CONFIG = {
    "swahili_to_swedish": {
        "source_code": SWAHILI_CODE,
        "target_code": SWEDISH_CODE,
        "source_language": "swahili",
        "target_language": "svenska",
    },
    "swedish_to_swahili": {
        "source_code": SWEDISH_CODE,
        "target_code": SWAHILI_CODE,
        "source_language": "svenska",
        "target_language": "swahili",
    },
}


def translate_word(word: str, direction: str) -> dict | None:
    """
    Översätter ett enskilt ord via Google Translate.

    Returnerar None om översättningen misslyckas eller inte är ett ord.
    """
    config = DIRECTION_CONFIG[direction]
    normalized_word = word.strip()

    try:
        raw_translation = _call_google_translate(
            normalized_word,
            config["source_code"],
            config["target_code"],
        )
    except Exception:
        return None

    if not raw_translation:
        return None

    main_translation, alternatives = _parse_translation_response(raw_translation)

    if not is_single_word(main_translation):
        return None

    valid_alternatives = [
        alt for alt in alternatives if is_single_word(alt) and alt != main_translation
    ]

    return {
        "word": normalized_word,
        "translation": main_translation,
        "part_of_speech": None,
        "alternative_translations": valid_alternatives,
        "pronunciation": None,
        "notes": "Översättning från Google Translate. Endast ordnivå – inte verifierad lexikonpost.",
        "example": None,
        "source_language": config["source_language"],
        "target_language": config["target_language"],
        "from_google": True,
    }


def _call_google_translate(text: str, source: str, target: str) -> str:
    """Anropar Google Translate via officiellt API eller deep-translator."""
    api_key = os.environ.get("GOOGLE_TRANSLATE_API_KEY")

    if api_key:
        return _translate_with_api(text, source, target, api_key)

    return GoogleTranslator(source=source, target=target).translate(text)


def _translate_with_api(text: str, source: str, target: str, api_key: str) -> str:
    """Använder Google Cloud Translation API v2."""
    response = httpx.post(
        GOOGLE_TRANSLATE_URL,
        params={"key": api_key},
        data={
            "q": text,
            "source": source,
            "target": target,
            "format": "text",
        },
        timeout=10.0,
    )
    response.raise_for_status()

    translations = response.json()["data"]["translations"]
    return translations[0]["translatedText"]


def _parse_translation_response(raw: str) -> tuple[str, list[str]]:
    """
    Delar upp Google-svar i huvudöversättning och alternativ.

    Google kan returnera t.ex. "meza, bodi" för ett ord.
    """
    cleaned = raw.strip()
    parts = [part.strip() for part in re.split(r"[,;/]", cleaned) if part.strip()]

    if not parts:
        return cleaned, []

    return parts[0], parts[1:]
