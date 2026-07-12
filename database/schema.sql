CREATE TABLE IF NOT EXISTS dictionary_entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    swahili_word TEXT NOT NULL,
    swedish_word TEXT NOT NULL,
    part_of_speech TEXT,
    alternative_translations TEXT,
    pronunciation TEXT,
    notes TEXT,
    example TEXT
);

CREATE INDEX IF NOT EXISTS idx_swahili_word ON dictionary_entries (LOWER(swahili_word));
CREATE INDEX IF NOT EXISTS idx_swedish_word ON dictionary_entries (LOWER(swedish_word));
