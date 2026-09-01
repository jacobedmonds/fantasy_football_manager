from pathlib import Path


# Project directories
PYTHON_ENGINE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = PYTHON_ENGINE_DIR.parent

DATASETS_DIR = PROJECT_ROOT / "datasets"
ENGINE_DATA_DIR = PYTHON_ENGINE_DIR / "data"


# Sleeper data
PLAYERS_JSON = ENGINE_DATA_DIR / "players.json"
PLAYERS_CSV = ENGINE_DATA_DIR / "players.csv"


# FantasyPros ADP
ADP_RAW = DATASETS_DIR / "adp.csv"
ADP_CLEAN = DATASETS_DIR / "adp_clean.csv"


# CBS projections
CBS_PROJECTIONS_RAW = DATASETS_DIR / "cbs_projections_raw.csv"
CBS_PROJECTIONS = DATASETS_DIR / "cbs_projections.csv"


# Combined datasets
MASTER_PLAYERS = ENGINE_DATA_DIR / "master_players.csv"

FINAL_DATASET = (
    ENGINE_DATA_DIR
    / "master_players_with_projections.csv"
)

PLAYER_VALUES = (
    ENGINE_DATA_DIR
    / "player_values.csv"
)

DRAFT_STATE = (
    ENGINE_DATA_DIR
    / "draft_state.json"
)

LEAGUE_SETTINGS = (
    ENGINE_DATA_DIR
    / "league_settings.json"
)

def ensure_directories():
    DATASETS_DIR.mkdir(parents=True, exist_ok=True)
    ENGINE_DATA_DIR.mkdir(parents=True, exist_ok=True)