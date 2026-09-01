from fastapi import (
    FastAPI,
    HTTPException,
    Query,
)

from python_engine.config import (
    BENCH_SPOTS,
    FLEX_POSITIONS,
    IR_SPOTS,
    LEAGUE_NAME,
    NUM_TEAMS,
    STARTERS,
)

from python_engine.draft.draft_manager import (
    draft_player as record_draft_pick,
    get_next_pick_for_team,
    get_pick_context,
    get_team_roster,
    load_players,
    load_state,
    undo_last_pick,
    get_recommendation_data,
)

from pydantic import BaseModel, Field
import python_engine.config as config
import python_engine.draft.draft_manager as draft_manager

app = FastAPI(
    title="Fantasy Football Manager API",
    version="0.1.0",
)

class DraftPickRequest(BaseModel):
    player_name: str = Field(
        min_length=1
    )
    team_name: str | None = None

class LeagueSettingsRequest(BaseModel):
    league_name: str = Field(
        min_length=1,
        max_length=100,
    )
    number_of_teams: int = Field(
        ge=2,
        le=32,
    )
    draft_slot: int = Field(
        ge=1,
        le=32,
    )
    starters: dict[str, int]
    bench_spots: int = Field(
        ge=0,
        le=30,
    )
    ir_spots: int = Field(
        ge=0,
        le=20,
    )
    flex_positions: list[str]

@app.get("/api/health")
def health():
    return {
        "status": "ok",
        "service": (
            "fantasy-football-manager"
        ),
    }

@app.get("/api/league")
def league():
    settings = config.league_settings()
    try:
        state = load_state()
        settings["draft_slot"] = (
            state["draft_slot"]
        )
    except FileNotFoundError:
        settings["draft_slot"] = 1
    return settings

@app.put("/api/league")
def update_league(
    request: LeagueSettingsRequest
):
    positions = {
        "QB",
        "RB",
        "WR",
        "TE",
        "FLEX",
        "K",
        "DEF",
    }

    starters = {
        position: request.starters.get(
            position,
            0,
        )
        for position in positions
    }

    if any(
        value < 0 or value > 20
        for value in starters.values()
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Starter counts must be "
                "between 0 and 20."
            ),
        )

    flex_positions = {
        position.upper()
        for position
        in request.flex_positions
    }

    if not flex_positions.issubset(
        {"RB", "WR", "TE"}
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "FLEX can only include "
                "RB, WR, and TE."
            ),
        )

    old_team_count = config.NUM_TEAMS

    if (
        request.draft_slot
        > request.number_of_teams
    ):
        raise HTTPException(
            status_code=400,
            detail=(
                "Draft position cannot be greater "
                "than the number of teams."
            ),
        )

    try:
        state = load_state()
    except FileNotFoundError:
        state = None

    draft_order_changed = (
        state
        and (
            request.number_of_teams
            != old_team_count
            or request.draft_slot
            != state["draft_slot"]
        )
    )

    if (
        draft_order_changed
        and state["picks"]
    ):
        raise HTTPException(
            status_code=409,
            detail=(
                "Undo existing picks before "
                "changing the team count or "
                "draft position."
            ),
        )

    settings = {
        "league_name": (
            request.league_name.strip()
        ),
        "number_of_teams": (
            request.number_of_teams
        ),
        "starters": starters,
        "bench_spots": (
            request.bench_spots
        ),
        "ir_spots": request.ir_spots,
        "flex_positions": sorted(
            flex_positions
        ),
    }

    config.save_league_settings(settings)

    # Update values imported by the draft engine.
    draft_manager.NUM_TEAMS = (
        config.NUM_TEAMS
    )
    draft_manager.BENCH_SPOTS = (
        config.BENCH_SPOTS
    )

    # A new team count requires rebuilding the
    # empty draft order.
    if draft_order_changed:
        draft_order = [
            f"Team {number}"
            for number in range(
                1,
                request.number_of_teams + 1,
            )
        ]

        draft_order[
            request.draft_slot - 1
        ] = state["my_team"]

        state["draft_slot"] = (
            request.draft_slot
        )
        state["draft_order"] = draft_order

        draft_manager.save_state(state)
    return league()

@app.get("/api/draft")
def draft_state():
    try:
        state = load_state()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error
    current_context = get_pick_context(
        state["current_pick"],
        state["draft_order"]
    )
    next_pick = get_next_pick_for_team(
        state,
        state["my_team"],
        state["current_pick"]
    )
    return {
        "my_team": state["my_team"],
        "draft_slot": state["draft_slot"],
        "draft_order": state["draft_order"],
        "current_pick": state["current_pick"],
        "current_round": (
            current_context["round"]
        ),
        "pick_in_round": (
            current_context["pick_in_round"]
        ),
        "team_on_clock": (
            current_context["team"]
        ),
        "my_next_pick": next_pick,
        "picks": state["picks"],
        "my_roster": get_team_roster(
            state,
            state["my_team"]
        ),
    }

@app.get("/api/players/available")
def available_players(
    limit: int = Query(
        default=50,
        ge=1,
        le=599
    ),
    position: str | None = None,
):
    try:
        players = load_players()
        state = load_state()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

    drafted_player_ids = {
        pick["player_id"]
        for pick in state["picks"]
    }
    available = []
    for player in players:
        if (
            player["player_id"]
            in drafted_player_ids
        ):
            continue
        if (
            position is not None
            and player["position"]
            != position.upper()
        ):
            continue

        """
        has_offensive_rank = bool(
            player.get("model_rank")
        )
        has_special_rank = bool(
            player.get(
                "special_teams_rank"
            )
        )
        if not (
            has_offensive_rank
            or has_special_rank
        ):
            continue
        """

        
        available.append(player)

    def sort_key(player):
        if player.get("model_rank"):
            return (
                0,
                int(player["model_rank"]),
                player["name"]
            )
        if player.get("special_teams_rank"):
            return (
                1,
                int(player["special_teams_rank"]),
                player["name"]
            )
        if player.get("consensus_adp"):
            return (
                2,
                float(player["consensus_adp"]),
                player["name"]
            )
        return (
            3,
            float("inf"),
            player["name"]
        )

    available.sort(key=sort_key)
    return {
        "count": len(available),
        "players": [
            player_response(player)
            for player in available[:limit]
        ],
    }

@app.post("/api/draft/picks")
def create_draft_pick(
    request: DraftPickRequest
):
    try:
        record_draft_pick(
            player_name=request.player_name,
            team_name=request.team_name,
        )
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error

    return draft_state()

@app.delete("/api/draft/picks/latest")
def delete_latest_draft_pick():
    try:
        undo_last_pick()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error
    except ValueError as error:
        raise HTTPException(
            status_code=400,
            detail=str(error)
        ) from error
    return draft_state()

@app.post("/api/draft/reset")
def reset_draft():
    try:
        state = load_state()
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error),
        ) from error

    state["current_pick"] = 1
    state["picks"] = []

    draft_manager.save_state(state)

    return draft_state()


def optional_float(value):
    if value in ("", None):
        return None
    return float(value)

def optional_int(value):
    if value in ("", None):
        return None
    return int(value)

@app.get("/api/draft/recommendations")
def draft_recommendations(
    limit: int = Query(
        default=10,
        ge=1,
        le=50
    )
):
    try:
        return get_recommendation_data(
            limit=limit
        )
    except FileNotFoundError as error:
        raise HTTPException(
            status_code=404,
            detail=str(error)
        ) from error

def player_response(player):
    position = player["position"]
    if position in {"K", "DEF"}:
        vor = optional_float(
            player.get("special_teams_vor")
        )
    else:
        vor = optional_float(
            player.get("vor")
        )
    return {
        "player_id": player["player_id"],
        "name": player["name"],
        "team": player["team"],
        "position": position,
        "projected_points": optional_float(
            player.get(
                "projected_fantasy_points"
            )
        ),
        "vor": vor,
        "model_rank": optional_int(
            player.get("model_rank")
        ),
        "position_rank": optional_int(
            player.get(
                "model_position_rank"
            )
        ),
        "special_teams_rank": optional_int(
            player.get(
                "special_teams_rank"
            )
        ),
        "tier": optional_int(
            player.get("tier")
        ),
        "consensus_adp": optional_float(
            player.get("consensus_adp")
        ),
        "value_label": player.get(
            "value_label",
            ""
        ),
        "review_required": (
            player.get("review_required")
            == "True"
        ),
        "projection_is_estimate": (
            player.get(
                "projection_is_estimate"
            )
            == "True"
        ),
        "injury_status": (
            player.get("injury_status")
            or None
        ),
    }