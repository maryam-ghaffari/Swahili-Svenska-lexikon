"""FastAPI-backend för Swahili ↔ Svenska lexikonet."""

from pathlib import Path

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from src.database import init_database, search_word
from src.translator import translate_word
from src.validation import validate_single_word

STATIC_DIR = Path(__file__).parent.parent / "static"

app = FastAPI(
    title="Swahili ↔ Svenska Lexikon",
    description="Ett tvåspråkigt lexikon – endast enskilda ord stöds.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["GET"],
    allow_headers=["*"],
)

app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class SearchResponse(BaseModel):
    word: str
    translation: str
    part_of_speech: str | None = None
    alternative_translations: list[str] = Field(default_factory=list)
    pronunciation: str | None = None
    notes: str | None = None
    example: str | None = None
    source_language: str
    target_language: str
    from_google: bool = False


class ErrorResponse(BaseModel):
    error: str


@app.on_event("startup")
def on_startup() -> None:
    """Initierar databasen vid uppstart."""
    init_database()


@app.get("/")
async def index() -> FileResponse:
    """Serverar startsidan."""
    return FileResponse(STATIC_DIR / "index.html")


@app.get(
    "/api/search",
    response_model=SearchResponse,
    responses={
        400: {"model": ErrorResponse},
        404: {"model": ErrorResponse},
    },
)
async def api_search(
    q: str = Query(..., description="Ordet som ska sökas"),
    direction: str = Query(
        ...,
        description="Sökriktning: swahili_to_swedish eller swedish_to_swahili",
    ),
) -> SearchResponse:
    """
    Söker efter ett ord i lexikonet.

    Validerar att inmatningen är exakt ett ord innan sökning sker.
    """
    if direction not in ("swahili_to_swedish", "swedish_to_swahili"):
        raise HTTPException(
            status_code=400,
            detail="Ogiltig sökriktning. Använd swahili_to_swedish eller swedish_to_swahili.",
        )

    is_valid, error_message = validate_single_word(q)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_message)

    result = search_word(q, direction)
    if result is not None:
        return SearchResponse(**result)

    # Fallback: Google Translate för ord som saknas i lexikonet
    google_result = translate_word(q, direction)
    if google_result is not None:
        return SearchResponse(**google_result)

    raise HTTPException(status_code=404, detail="Ordet finns inte i lexikonet.")
