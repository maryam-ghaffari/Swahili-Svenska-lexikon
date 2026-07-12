"""Validering av sökord – endast ett enskilt ord tillåts."""

import re

# Felmeddelanden
MSG_EMPTY = "Inmatningen får inte vara tom."
MSG_NOT_SINGLE_WORD = "Endast ett ord kan översättas. Meningar och fraser stöds inte."

# Skiljetecken som kan separera flera ord
PUNCTUATION_SEPARATORS = re.compile(r"[,;:.!?/\\|&]+")


def is_single_word(text: str) -> bool:
    """Kontrollerar om texten är exakt ett ord."""
    if text is None:
        return False

    trimmed = text.strip()
    if not trimmed:
        return False

    if re.search(r"\s", trimmed):
        return False

    parts = [part for part in PUNCTUATION_SEPARATORS.split(trimmed) if part]
    return len(parts) == 1


def validate_single_word(input_text: str) -> tuple[bool, str | None]:
    """
    Validerar att inmatningen är exakt ett ord.

    Regler:
    - Ignorera inledande och avslutande mellanslag
    - Avvisa tom inmatning
    - Avvisa mellanslag, radbrytningar och flera ord
    - Avvisa flera ord separerade med skiljetecken
    """
    if input_text is None:
        return False, MSG_EMPTY

    if not is_single_word(input_text):
        trimmed = input_text.strip() if input_text else ""
        if not trimmed:
            return False, MSG_EMPTY
        return False, MSG_NOT_SINGLE_WORD

    return True, None
