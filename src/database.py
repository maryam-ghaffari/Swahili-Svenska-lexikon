"""Databaslogik för Swahili ↔ Svenska lexikonet."""

import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).parent.parent / "database" / "lexikon.db"


def get_connection() -> sqlite3.Connection:
    """Skapar en databasanslutning med radnamn."""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_database() -> None:
    """Initierar databasen med schema och exempeldata om den inte finns."""
    schema_path = DATABASE_PATH.parent / "schema.sql"
    seed_path = DATABASE_PATH.parent / "seed_data.sql"

    DATABASE_PATH.parent.mkdir(parents=True, exist_ok=True)

    with get_connection() as conn:
        conn.executescript(schema_path.read_text(encoding="utf-8"))

        # Lägg bara in seed-data om tabellen är tom
        count = conn.execute("SELECT COUNT(*) FROM dictionary_entries").fetchone()[0]
        if count == 0:
            conn.executescript(seed_path.read_text(encoding="utf-8"))
        else:
            # Säkerställ att nya ord från seed finns även i befintlig databas
            conn.execute(
                """
                INSERT INTO dictionary_entries
                    (swahili_word, swedish_word, part_of_speech, example)
                SELECT 'rangi', 'färg', 'substantiv', 'Rangi'
                WHERE NOT EXISTS (
                    SELECT 1 FROM dictionary_entries WHERE LOWER(swedish_word) = 'färg'
                )
                """
            )

        conn.commit()


def search_word(query: str, direction: str) -> dict | None:
    """
    Söker efter ett ord i lexikonet.

    Args:
        query: Det sökta ordet (redan validerat)
        direction: 'swahili_to_swedish' eller 'swedish_to_swahili'

    Returns:
        Ordbokspost som dict, eller None om ordet inte hittas.
    """
    normalized = query.strip().lower()

    if direction == "swahili_to_swedish":
        column = "swahili_word"
        translation_column = "swedish_word"
        source_lang = "swahili"
        target_lang = "svenska"
    else:
        column = "swedish_word"
        translation_column = "swahili_word"
        source_lang = "svenska"
        target_lang = "swahili"

    sql = f"""
        SELECT id, swahili_word, swedish_word, part_of_speech,
               alternative_translations, pronunciation, notes, example
        FROM dictionary_entries
        WHERE LOWER({column}) = ?
        LIMIT 1
    """

    with get_connection() as conn:
        row = conn.execute(sql, (normalized,)).fetchone()

    if row is None:
        return None

    return {
        "id": row["id"],
        "word": row[column],
        "translation": row[translation_column],
        "part_of_speech": row["part_of_speech"],
        "alternative_translations": _parse_alternatives(row["alternative_translations"]),
        "pronunciation": row["pronunciation"],
        "notes": row["notes"],
        "example": row["example"],
        "source_language": source_lang,
        "target_language": target_lang,
    }


def _parse_alternatives(value: str | None) -> list[str]:
    """Delar upp alternativa översättningar till en lista."""
    if not value:
        return []
    return [alt.strip() for alt in value.split(",") if alt.strip()]
