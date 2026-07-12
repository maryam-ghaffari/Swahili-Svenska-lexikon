/**
 * Swahili ↔ Svenska Lexikon – klientlogik
 * Hanterar sökriktning, API-anrop och resultatvisning.
 */

const DIRECTIONS = {
    swahili_to_swedish: {
        label: "Sök ett ord på Swahili",
        placeholder: "t.ex. habari",
    },
    swedish_to_swahili: {
        label: "Sök ett ord på Svenska",
        placeholder: "t.ex. tack",
    },
};

let currentDirection = "swahili_to_swedish";

// Lokalt: peka mot backend på port 8000. I produktion: samma server.
const isLocal =
    window.location.hostname === "localhost" ||
    window.location.hostname === "127.0.0.1";
const API_BASE =
    isLocal && window.location.port !== "8000"
        ? "http://127.0.0.1:8000"
        : "";

const form = document.getElementById("search-form");
const searchInput = document.getElementById("search-input");
const searchLabel = document.getElementById("search-label");
const searchBtn = document.getElementById("search-btn");
const messageArea = document.getElementById("message-area");
const resultSection = document.getElementById("result-section");
const directionButtons = document.querySelectorAll(".direction-btn");

// Resultatelement
const resultWord = document.getElementById("result-word");
const resultTranslation = document.getElementById("result-translation");
const resultPos = document.getElementById("result-pos");
const resultAlternatives = document.getElementById("result-alternatives");
const resultPronunciation = document.getElementById("result-pronunciation");
const resultExample = document.getElementById("result-example");
const resultNotes = document.getElementById("result-notes");
const resultSourceBadge = document.getElementById("result-source-badge");

const detailRows = {
    pos: document.getElementById("detail-pos-row"),
    alternatives: document.getElementById("detail-alternatives-row"),
    pronunciation: document.getElementById("detail-pronunciation-row"),
    example: document.getElementById("detail-example-row"),
    notes: document.getElementById("detail-notes-row"),
};

/** Uppdaterar gränssnittet efter vald sökriktning. */
function updateDirectionUI(direction) {
    currentDirection = direction;
    const config = DIRECTIONS[direction];

    searchLabel.textContent = config.label;
    searchInput.placeholder = config.placeholder;

    directionButtons.forEach((btn) => {
        const isActive = btn.dataset.direction === direction;
        btn.classList.toggle("active", isActive);
        btn.setAttribute("aria-pressed", String(isActive));
    });
}

/** Visar ett felmeddelande och döljer resultat. */
function showError(message) {
    messageArea.textContent = message;
    messageArea.className = "message-area error";
    messageArea.hidden = false;
    resultSection.hidden = true;
}

/** Rensar felmeddelanden. */
function clearMessage() {
    messageArea.hidden = true;
    messageArea.textContent = "";
    messageArea.className = "message-area";
}

/** Visar eller döljer en detaljrad beroende på om värdet finns. */
function setDetailRow(rowKey, element, value) {
    if (value) {
        element.textContent = value;
        detailRows[rowKey].hidden = false;
    } else {
        element.textContent = "";
        detailRows[rowKey].hidden = true;
    }
}

/** Visar sökresultat i resultatkortet. */
function showResult(data) {
    clearMessage();

    resultWord.textContent = data.word;
    resultTranslation.textContent = data.translation;

    setDetailRow("pos", resultPos, data.part_of_speech);

    const alternatives = data.alternative_translations?.length
        ? data.alternative_translations.join(", ")
        : null;
    setDetailRow("alternatives", resultAlternatives, alternatives);
    setDetailRow("pronunciation", resultPronunciation, data.pronunciation);
    setDetailRow("example", resultExample, data.example);
    setDetailRow("notes", resultNotes, data.notes);

    if (data.from_google) {
        resultSourceBadge.hidden = false;
    } else {
        resultSourceBadge.hidden = true;
    }

    resultSection.hidden = false;
}

/** Utför sökning mot API:et. */
async function performSearch(query) {
    clearMessage();
    searchBtn.disabled = true;

    const params = new URLSearchParams({
        q: query,
        direction: currentDirection,
    });

    try {
        const response = await fetch(`${API_BASE}/api/search?${params}`);

        let data;
        try {
            data = await response.json();
        } catch {
            showError(
                "Servern svarade inte korrekt. Starta backend med: uvicorn src.app:app --reload"
            );
            return;
        }

        if (!response.ok) {
            showError(data.detail || "Ett fel uppstod vid sökningen.");
            return;
        }

        showResult(data);
    } catch {
        showError(
            "Kunde inte ansluta till servern. Kör först: uvicorn src.app:app --reload och öppna http://127.0.0.1:8000"
        );
    } finally {
        searchBtn.disabled = false;
    }
}

// Händelselyssnare: sökriktning
directionButtons.forEach((btn) => {
    btn.addEventListener("click", () => {
        updateDirectionUI(btn.dataset.direction);
        searchInput.focus();
    });
});

// Händelselyssnare: formulär
form.addEventListener("submit", (event) => {
    event.preventDefault();
    performSearch(searchInput.value);
});

// Initiera
updateDirectionUI(currentDirection);
