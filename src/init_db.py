"""Initierar databasen. Kör: python -m src.init_db"""

from src.database import init_database

if __name__ == "__main__":
    init_database()
    print("Databasen har initierats.")
