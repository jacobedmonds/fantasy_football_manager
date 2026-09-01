import argparse
import csv
import json
from datetime import datetime

from python_engine.paths import (
    DRAFT_STATE,
    PLAYER_VALUES,
)
from python_engine.utils.name_utils import (
    normalize_name,
)
from collections import Counter
from python_engine.config import (
    BENCH_SPOTS,
    FLEX_POSITIONS,
    NUM_TEAMS,
    STARTERS,
)

STARTER_NEED_BONUS = 15.0
FLEX_NEED_BONUS = 7.5
UNLIKELY_RETURN_BONUS = 10.0
BORDERLINE_RETURN_BONUS = 5.0

SPECIAL_TEAMS_POSITIONS = {
    "K",
    "DEF",
}

SPECIAL_TEAMS_WATCH_LIMIT = 3
SPECIAL_TEAMS_RUN_SIZE = 2

def load_players():
    with open(
        PLAYER_VALUES,
        "r",
        encoding="utf-8"
    ) as file:
        return list(csv.DictReader(file))

def load_state():
    if not DRAFT_STATE.exists():
        raise FileNotFoundError(
            "No draft has been started. Run:\n"
            "python3 -m "
            "python_engine.draft.draft_manager new"
        )
    with open(
        DRAFT_STATE,
        "r",
        encoding="utf-8"
    ) as file:
        return json.load(file)

def save_state(state):
    with open(
        DRAFT_STATE,
        "w",
        encoding="utf-8"
    ) as file:
        json.dump(
            state,
            file,
            indent=2
        )

def get_pick_context(pick_number, draft_order):
    round_number = (
        (pick_number - 1) // NUM_TEAMS
    ) + 1

    pick_in_round = (
        (pick_number - 1) % NUM_TEAMS
    )
    # Odd rounds move forward.
    if round_number % 2 == 1:
        team_index = pick_in_round
    # Even rounds move backward.
    else:
        team_index = (
            NUM_TEAMS
            - 1
            - pick_in_round
        )
    return {
        "round": round_number,
        "pick_in_round": pick_in_round + 1,
        "team": draft_order[team_index],
    }

def create_new_draft(
    my_team,
    draft_slot,
    force=False
):
    if DRAFT_STATE.exists() and not force:
        raise FileExistsError(
            "A draft already exists.\n"
            "Use 'new --force' only if you want "
            "to replace it."
        )
    if not 1 <= draft_slot <= NUM_TEAMS:
        raise ValueError(
            f"Draft slot must be between "
            f"1 and {NUM_TEAMS}."
        )
    draft_order = [
        f"Team {number}"
        for number in range(
            1,
            NUM_TEAMS + 1
        )
    ]
    draft_order[draft_slot - 1] = my_team
    state = {
        "created_at": datetime.now().isoformat(
            timespec="seconds"
        ),
        "my_team": my_team,
        "draft_slot": draft_slot,
        "draft_order": draft_order,
        "current_pick": 1,
        "picks": [],
    }
    save_state(state)
    print(f"New draft created: {DRAFT_STATE}")
    print(f"Your team: {my_team}")
    print(f"Your draft slot: {draft_slot}")
    print()
    print("Draft order:")
    for slot, team in enumerate(
        draft_order,
        start=1
    ):
        print(f"  {slot}: {team}")

def find_player(players, player_name):
    normalized_search = normalize_name(
        player_name
    )
    matches = [
        player
        for player in players
        if normalize_name(player["name"])
        == normalized_search
    ]
    if not matches:
        raise ValueError(
            f"Player not found: {player_name}"
        )
    if len(matches) > 1:
        raise ValueError(
            f"Multiple players found: {player_name}"
        )
    return matches[0]


def draft_player(
    player_name,
    team_name=None
):
    players = load_players()
    state = load_state()
    pick_context = get_pick_context(
        state["current_pick"],
        state["draft_order"]
    )
    if team_name is None:
        team_name = pick_context["team"]
    player = find_player(
        players,
        player_name
    )
    drafted_player_ids = {
        pick["player_id"]
        for pick in state["picks"]
    }
    if player["player_id"] in drafted_player_ids:
        raise ValueError(
            f"{player['name']} has already "
            "been drafted."
        )
    pick = {
        "pick_number": state["current_pick"],
        "round": pick_context["round"],
        "pick_in_round": (
            pick_context["pick_in_round"]
        ),
        "player_id": player["player_id"],
        "name": player["name"],
        "position": player["position"],
        "team": player["team"],
        "drafted_by": team_name,
    }
    state["picks"].append(pick)
    state["current_pick"] += 1
    save_state(state)
    print(
        f"Pick {pick['pick_number']}: "
        f"{player['name']} "
        f"({player['position']}) "
        f"drafted by {team_name}"
    )


def undo_last_pick():
    state = load_state()
    if not state["picks"]:
        raise ValueError(
            "There are no picks to undo."
        )
    removed_pick = state["picks"].pop()
    state["current_pick"] = (
        removed_pick["pick_number"]
    )
    save_state(state)
    print(
        f"Undid pick "
        f"{removed_pick['pick_number']}: "
        f"{removed_pick['name']}"
    )

def show_available(limit):
    players = load_players()
    state = load_state()
    drafted_player_ids = {
        pick["player_id"]
        for pick in state["picks"]
    }
    available = [
        player
        for player in players
        if (
            player["player_id"]
            not in drafted_player_ids
            and player.get(
                "draft_relevant"
            ) == "True"
            and player.get("model_rank")
        )
    ]
    available.sort(
        key=lambda player: int(
            player["model_rank"]
        )
    )
    print()
    print(
        f"Current pick: "
        f"{state['current_pick']}"
    )
    print()
    print(
        f"{'Rank':<6}"
        f"{'Player':<25}"
        f"{'Pos':<6}"
        f"{'Tier':<6}"
        f"{'VOR':<9}"
        f"{'ADP':<8}"
        f"{'Label'}"
    )
    print("-" * 85)
    for player in available[:limit]:
        print(
            f"{player['model_rank']:<6}"
            f"{player['name']:<25}"
            f"{player['position']:<6}"
            f"{player['tier']:<6}"
            f"{player['vor']:<9}"
            f"{player['consensus_adp']:<8}"
            f"{player['value_label']}"
        )


def show_picks():
    state = load_state()
    if not state["picks"]:
        print("No players have been drafted.")
        return
    for pick in state["picks"]:
        print(
            f"{pick['pick_number']:<4} "
            f"{pick['name']:<25} "
            f"{pick['position']:<4} "
            f"{pick['drafted_by']}"
        )

def show_roster(team_name=None):
    state = load_state()
    if team_name is None:
        team_name = state["my_team"]
    roster = [
        pick
        for pick in state["picks"]
        if pick["drafted_by"] == team_name
    ]
    position_counts = Counter(
        pick["position"]
        for pick in roster
    )
    print()
    print("=" * 60)
    print(f"ROSTER: {team_name}")
    print("=" * 60)
    if not roster:
        print("No players drafted.")
    else:
        for pick in roster:
            print(
                f"Pick "
                f"{pick['pick_number']:<4} "
                f"{pick['name']:<25} "
                f"{pick['position']:<4} "
                f"{pick['team']}"
            )
    print()
    print("Position counts:")
    for position in [
        "QB",
        "RB",
        "WR",
        "TE",
        "K",
        "DEF",
    ]:
        count = position_counts[position]
        required = STARTERS[position]
        print(
            f"  {position}: "
            f"{count} drafted | "
            f"{required} required starter"
        )
    # Determine how many FLEX positions
    # can currently be filled.
    eligible_players = sum(
        position_counts[position]
        for position in FLEX_POSITIONS
    )
    required_position_players = sum(
        min(
            position_counts[position],
            STARTERS[position]
        )
        for position in FLEX_POSITIONS
    )
    extra_flex_players = max(
        0,
        eligible_players
        - required_position_players
    )
    flex_filled = min(
        extra_flex_players,
        STARTERS["FLEX"]
    )
    total_roster_spots = (
        sum(STARTERS.values())
        + BENCH_SPOTS
    )
    roster_spots_remaining = (
        total_roster_spots
        - len(roster)
    )
    print()
    print(
        f"FLEX filled: "
        f"{flex_filled}/"
        f"{STARTERS['FLEX']}"
    )
    print(
        f"Roster spots remaining: "
        f"{roster_spots_remaining}"
    )

def show_special_teams_watchlist(
    players,
    drafted_player_ids,
    position_counts
):
    print()
    print("=" * 80)
    print("SPECIAL-TEAMS WATCHLIST")
    print("=" * 80)
    for position in ["K", "DEF"]:
        if (
            position_counts[position]
            >= STARTERS[position]
        ):
            print()
            print(
                f"{position}: position filled"
            )
            continue
        available = [
            player
            for player in players
            if (
                player["position"] == position
                and player["player_id"]
                not in drafted_player_ids
                and player.get(
                    "special_teams_rank"
                )
            )
        ]
        available.sort(
            key=lambda player: int(
                player["special_teams_rank"]
            )
        )
        print()
        print(position)
        for player in available[
            :SPECIAL_TEAMS_WATCH_LIMIT
        ]:
            estimate = ""
            if (
                player.get(
                    "projection_is_estimate"
                )
                == "True"
            ):
                estimate = " ESTIMATE"

            adp = player.get(
                "consensus_adp",
                ""
            )
            if adp == "":
                adp = "N/A"
            print(
                f"  {position}"
                f"{player['special_teams_rank']:<3} "
                f"{player['name']:<25} "
                f"Points "
                f"{player['projected_fantasy_points']:<7} "
                f"VOR "
                f"{player['special_teams_vor']:<7} "
                f"ADP {adp}"
                f"{estimate}"
            )

def get_recommendation_data(limit=10):
    players = load_players()
    state = load_state()

    my_team = state["my_team"]
    current_pick = state["current_pick"]

    current_context = get_pick_context(
        current_pick,
        state["draft_order"]
    )

    next_pick = get_next_pick_for_team(
        state,
        my_team,
        current_pick
    )

    if current_context["team"] != my_team:
        return {
            "is_my_turn": False,
            "current_pick": current_pick,
            "team_on_clock": current_context["team"],
            "my_team": my_team,
            "my_next_pick": next_pick,
            "recommendations": [],
        }

    roster = get_team_roster(
        state,
        my_team
    )

    position_counts = Counter(
        pick["position"]
        for pick in roster
    )

    total_roster_spots = (
        sum(STARTERS.values())
        + BENCH_SPOTS
    )

    roster_spots_remaining = (
        total_roster_spots
        - len(roster)
    )

    special_teams_start_round = (
        total_roster_spots - 1
    )

    recent_picks = state["picks"][
        -NUM_TEAMS:
    ]

    recent_special_teams_picks = sum(
        pick["position"]
        in SPECIAL_TEAMS_POSITIONS
        for pick in recent_picks
    )

    special_teams_run = (
        recent_special_teams_picks
        >= SPECIAL_TEAMS_RUN_SIZE
    )

    promote_special_teams = (
        current_context["round"]
        >= special_teams_start_round
        or roster_spots_remaining <= 2
        or special_teams_run
    )

    drafted_player_ids = {
        pick["player_id"]
        for pick in state["picks"]
    }

    candidates = []

    for player in players:
        if (
            player["player_id"]
            in drafted_player_ids
        ):
            continue

        position = player["position"]

        if (
            position in SPECIAL_TEAMS_POSITIONS
            and position_counts[position]
            >= STARTERS[position]
        ):
            continue

        is_offensive_candidate = (
            player.get("model_rank")
            and player.get("draft_relevant")
            == "True"
        )

        is_special_teams_candidate = (
            promote_special_teams
            and position
            in SPECIAL_TEAMS_POSITIONS
            and player.get(
                "special_teams_rank"
            )
        )

        if not (
            is_offensive_candidate
            or is_special_teams_candidate
        ):
            continue

        need = get_roster_need(
            position_counts,
            position
        )

        if position in SPECIAL_TEAMS_POSITIONS:
            base_vor = float(
                player["special_teams_vor"]
            )
        else:
            base_vor = float(
                player["vor"]
            )

        score = base_vor

        if need == "STARTER":
            score += STARTER_NEED_BONUS
        elif need == "FLEX":
            score += FLEX_NEED_BONUS

        return_status = "Unknown"

        if (
            next_pick is not None
            and player.get("consensus_adp")
            not in ("", None)
        ):
            adp = float(
                player["consensus_adp"]
            )

            if adp < next_pick - 4:
                return_status = "Unlikely"
                score += UNLIKELY_RETURN_BONUS

            elif adp <= next_pick + 4:
                return_status = "Borderline"
                score += BORDERLINE_RETURN_BONUS

            else:
                return_status = "Likely"

        elif position in SPECIAL_TEAMS_POSITIONS:
            return_status = "Endgame"

        candidates.append({
            "player_id": player["player_id"],
            "name": player["name"],
            "team": player["team"],
            "position": position,
            "score": round(score, 1),
            "vor": round(base_vor, 1),
            "need": need,
            "consensus_adp": (
                float(player["consensus_adp"])
                if player.get("consensus_adp")
                not in ("", None)
                else None
            ),
            "return_status": return_status,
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
        })

    candidates.sort(
        key=lambda player: player["score"],
        reverse=True
    )

    return {
        "is_my_turn": True,
        "current_pick": current_pick,
        "team_on_clock": current_context["team"],
        "my_team": my_team,
        "my_next_pick": next_pick,
        "special_teams_promoted": (
            promote_special_teams
        ),
        "special_teams_run": special_teams_run,
        "recommendations": candidates[:limit],
    }

def show_recommendations(limit):
    players = load_players()
    state = load_state()
    my_team = state["my_team"]
    current_pick = state["current_pick"]
    current_context = get_pick_context(
        current_pick,
        state["draft_order"]
    )
    
    if current_context["team"] != my_team:
        print()
        print(
            f"It is currently "
            f"{current_context['team']}'s turn."
        )
        print(
            "Showing targets for your "
            "upcoming pick instead."
        )
        show_targets(limit)
        return

    next_pick = get_next_pick_for_team(
        state,
        my_team,
        current_pick
    )
    roster = get_team_roster(
        state,
        my_team
    )
    position_counts = Counter(
        pick["position"]
        for pick in roster
    )

    total_roster_spots = (
        sum(STARTERS.values())
        + BENCH_SPOTS
    )
    roster_spots_remaining = (
        total_roster_spots
        - len(roster)
    )
    special_teams_start_round = (
        total_roster_spots - 1
    )
    recent_picks = state["picks"][
        -NUM_TEAMS:
    ]
    recent_special_teams_picks = sum(
        pick["position"]
        in SPECIAL_TEAMS_POSITIONS
        for pick in recent_picks
    )
    special_teams_run = (
        recent_special_teams_picks
        >= SPECIAL_TEAMS_RUN_SIZE
    )
    promote_special_teams = (
        current_context["round"]
        >= special_teams_start_round
        or roster_spots_remaining <= 2
        or special_teams_run
    )

    drafted_player_ids = {
        pick["player_id"]
        for pick in state["picks"]
    }
    candidates = [
        player
        for player in players
        if (
            player["player_id"]
            not in drafted_player_ids
            and player.get("model_rank")
            and player.get("draft_relevant")
            == "True"
        )
    ]
    for player in candidates:
        candidates = []

        # Build the available candidate pool.
        for player in players:
            if (
                player["player_id"]
                in drafted_player_ids
            ):
                continue

            position = player["position"]

            # Never recommend a second K or DEF.
            if (
                position in SPECIAL_TEAMS_POSITIONS
                and position_counts[position]
                >= STARTERS[position]
            ):
                continue

            is_offensive_candidate = (
                player.get("model_rank")
                and player.get("draft_relevant")
                == "True"
            )

            is_special_teams_candidate = (
                promote_special_teams
                and position
                in SPECIAL_TEAMS_POSITIONS
                and player.get(
                    "special_teams_rank"
                )
            )

            if (
                is_offensive_candidate
                or is_special_teams_candidate
            ):
                candidates.append(player)


        # Score every candidate.
        for player in candidates:
            position = player["position"]

            need = get_roster_need(
                position_counts,
                position
            )

            if position in SPECIAL_TEAMS_POSITIONS:
                base_vor = float(
                    player["special_teams_vor"]
                )
            else:
                base_vor = float(
                    player["vor"]
                )

            score = base_vor

            player["_display_vor"] = round(
                base_vor,
                1
            )

            if need == "STARTER":
                score += STARTER_NEED_BONUS

            elif need == "FLEX":
                score += FLEX_NEED_BONUS

            return_status = "Unknown"

            if (
                next_pick is not None
                and player.get("consensus_adp")
                not in ("", None)
            ):
                adp = float(
                    player["consensus_adp"]
                )

                if adp < next_pick - 4:
                    return_status = "Unlikely"
                    score += UNLIKELY_RETURN_BONUS

                elif adp <= next_pick + 4:
                    return_status = "Borderline"
                    score += BORDERLINE_RETURN_BONUS

                else:
                    return_status = "Likely"

            elif position in SPECIAL_TEAMS_POSITIONS:
                return_status = "Endgame"

            player["_need"] = need

            player["_return_status"] = (
                return_status
            )

            player["_recommendation_score"] = round(
                score,
                1
            )

    candidates.sort(
        key=lambda player: float(
            player["_recommendation_score"]
        ),
        reverse=True
    )
    print()
    print("=" * 80)
    print("DRAFT RECOMMENDATIONS")
    print("=" * 80)
    print(
        f"Current overall pick: "
        f"{current_pick}"
    )
    print(
        f"Currently drafting: "
        f"{current_context['team']}"
    )
    print(f"Your team: {my_team}")
    if next_pick is not None:
        print(
            f"Your next pick after this: "
            f"{next_pick}"
        )
    else:
        print("Your next pick after this: None")
    print()
    print(
        f"{'Player':<25}"
        f"{'Pos':<5}"
        f"{'Score':<8}"
        f"{'VOR':<8}"
        f"{'Need':<10}"
        f"{'ADP':<8}"
        f"{'Returns?':<12}"
        f"{'Review'}"
    )
    print("-" * 100)
    for player in candidates[:limit]:
        review = ""
        if player.get(
            "review_required"
        ) == "True":
            review = "REVIEW"
        print(
            f"{player['name']:<25}"
            f"{player['position']:<5}"
            f"{player['_recommendation_score']:<8}"
            f"{player['_display_vor']:<8}"
            f"{player['_need']:<10}"
            f"{player['consensus_adp']:<8}"
            f"{player['_return_status']:<12}"
            f"{review}"
        )
    if promote_special_teams:
        print()
        print(
            "K/DEF have been promoted into "
            "the main recommendations."
        )

        if special_teams_run:
            print(
                "Reason: a special-teams "
                "draft run was detected."
            )

    else:
        print()
        print(
            "K/DEF remain endgame options "
            "and are shown below for monitoring."
        )

    show_special_teams_watchlist(
        players,
        drafted_player_ids,
        position_counts
    )        

def show_targets(limit):
    players = load_players()
    state = load_state()

    my_team = state["my_team"]
    current_pick = state["current_pick"]

    current_context = get_pick_context(
        current_pick,
        state["draft_order"]
    )

    # If it is currently our turn, target
    # the current pick. Otherwise find our
    # next selection.
    if current_context["team"] == my_team:
        target_pick = current_pick
    else:
        target_pick = get_next_pick_for_team(
            state,
            my_team,
            current_pick
        )

    if target_pick is None:
        print("Your draft is complete.")
        return

    following_pick = get_next_pick_for_team(
        state,
        my_team,
        target_pick
    )
    target_context = get_pick_context(
        target_pick,
        state["draft_order"]
    )
    roster = get_team_roster(
        state,
        my_team
    )
    position_counts = Counter(
        pick["position"]
        for pick in roster
    )
    drafted_player_ids = {
        pick["player_id"]
        for pick in state["picks"]
    }

    available = [
        player
        for player in players
        if (
            player["player_id"]
            not in drafted_player_ids
            and player.get("model_rank")
            and player.get("draft_relevant")
            == "True"
        )
    ]

    targets = []
    slide_watch = []

    for player in available:
        consensus_adp = player.get(
            "consensus_adp",
            ""
        )
        if consensus_adp in ("", None):
            continue
        adp = float(consensus_adp)

        # Estimate availability at our
        # upcoming selection.
        if adp < target_pick - 4:
            availability = "Long shot"
        elif adp <= target_pick + 4:
            availability = "Borderline"
        else:
            availability = "Likely"

        player["_target_availability"] = (
            availability
        )

        if availability == "Long shot":
            slide_watch.append(player)
            continue

        position = player["position"]
        need = get_roster_need(
            position_counts,
            position
        )

        score = float(player["vor"])

        if need == "STARTER":
            score += STARTER_NEED_BONUS
        elif need == "FLEX":
            score += FLEX_NEED_BONUS

        wait_status = "Unknown"

        # Determine whether the player is
        # likely to survive one more turn.
        if following_pick is not None:
            if adp < following_pick - 4:
                wait_status = "Unlikely"
                score += UNLIKELY_RETURN_BONUS
            elif adp <= following_pick + 4:
                wait_status = "Borderline"
                score += BORDERLINE_RETURN_BONUS
            else:
                wait_status = "Likely"

        player["_target_need"] = need
        player["_wait_status"] = wait_status
        player["_target_score"] = round(
            score,
            1
        )
        targets.append(player)

    targets.sort(
        key=lambda player: float(
            player["_target_score"]
        ),
        reverse=True
    )
    slide_watch.sort(
        key=lambda player: int(
            player["model_rank"]
        )
    )

    print()
    print("=" * 90)
    print("UPCOMING PICK TARGETS")
    print("=" * 90)
    print(f"Your team: {my_team}")
    print(
        f"Target pick: {target_pick} "
        f"(Round {target_context['round']}, "
        f"pick {target_context['pick_in_round']})"
    )
    if following_pick is not None:
        print(
            f"Following pick: "
            f"{following_pick}"
        )
    print()
    print(
        f"{'Player':<25}"
        f"{'Pos':<5}"
        f"{'Score':<8}"
        f"{'VOR':<8}"
        f"{'Need':<10}"
        f"{'ADP':<8}"
        f"{'At pick?':<12}"
        f"{'Wait again?':<13}"
        f"{'Review'}"
    )
    print("-" * 105)

    for player in targets[:limit]:
        review = ""
        if (
            player.get("review_required")
            == "True"
        ):
            review = "REVIEW"

        print(
            f"{player['name']:<25}"
            f"{player['position']:<5}"
            f"{player['_target_score']:<8}"
            f"{player['vor']:<8}"
            f"{player['_target_need']:<10}"
            f"{player['consensus_adp']:<8}"
            f"{player['_target_availability']:<12}"
            f"{player['_wait_status']:<13}"
            f"{review}"
        )

    print()
    print("=" * 90)
    print("SLIDE WATCH")
    print("=" * 90)
    print(
        "These players are unlikely to reach "
        "your target pick, but should be "
        "considered immediately if they fall."
    )
    print()
    for player in slide_watch[:5]:
        print(
            f"{player['name']:<25} "
            f"{player['position']:<4} "
            f"Model {player['model_rank']:<4} "
            f"ADP {player['consensus_adp']}"
        )

def get_team_roster(state, team_name):
    return [
        pick
        for pick in state["picks"]
        if pick["drafted_by"] == team_name
    ]

def get_next_pick_for_team(
    state,
    team_name,
    after_pick
):
    total_roster_spots = (
        sum(STARTERS.values())
        + BENCH_SPOTS
    )
    total_draft_picks = (
        NUM_TEAMS
        * total_roster_spots
    )
    for pick_number in range(
        after_pick + 1,
        total_draft_picks + 1
    ):
        context = get_pick_context(
            pick_number,
            state["draft_order"]
        )
        if context["team"] == team_name:
            return pick_number
    return None


def get_roster_need(position_counts, position):
    if (
        position in STARTERS
        and position != "FLEX"
        and position_counts[position]
        < STARTERS[position]
    ):
        return "STARTER"
    if position in FLEX_POSITIONS:
        eligible_players = sum(
            position_counts[flex_position]
            for flex_position in FLEX_POSITIONS
        )
        mandatory_filled = sum(
            min(
                position_counts[flex_position],
                STARTERS[flex_position]
            )
            for flex_position in FLEX_POSITIONS
        )
        flex_filled = min(
            max(
                0,
                eligible_players
                - mandatory_filled
            ),
            STARTERS["FLEX"]
        )
        if flex_filled < STARTERS["FLEX"]:
            return "FLEX"
    return "DEPTH"    

def build_parser():
    parser = argparse.ArgumentParser(
        description=(
            "Hypebeast INC. live draft manager"
        )
    )
    commands = parser.add_subparsers(
        dest="command",
        required=True
    )
    new_command = commands.add_parser(
        "new"
    )
    new_command.add_argument(
        "--my-team",
        required=True
    )
    new_command.add_argument(
        "--draft-slot",
        required=True,
        type=int
    )
    new_command.add_argument(
        "--force",
        action="store_true"
    )
    draft_command = commands.add_parser(
        "draft"
    )
    draft_command.add_argument(
        "player_name"
    )
    draft_command.add_argument(
        "--team"
    )
    available_command = commands.add_parser(
        "available"
    )
    available_command.add_argument(
        "--limit",
        type=int,
        default=20
    )
    commands.add_parser("undo")
    commands.add_parser("picks")
    roster_command = commands.add_parser(
        "roster"
    )
    roster_command.add_argument(
        "--team"
    )    
    recommend_command = commands.add_parser(
    "recommend"
    )
    recommend_command.add_argument(
        "--limit",
        type=int,
        default=10
    )
    targets_command = commands.add_parser(
        "targets"
    )
    targets_command.add_argument(
        "--limit",
        type=int,
        default=10
    )
    return parser


def main():
    parser = build_parser()
    arguments = parser.parse_args()

    if arguments.command == "new":
        create_new_draft(
            my_team=arguments.my_team,
            draft_slot=arguments.draft_slot,
            force=arguments.force
        )
    elif arguments.command == "draft":
        draft_player(
            arguments.player_name,
            arguments.team
        )
    elif arguments.command == "available":
        show_available(
            arguments.limit
        )
    elif arguments.command == "undo":
        undo_last_pick()
    elif arguments.command == "picks":
        show_picks()
    elif arguments.command == "roster":
        show_roster(
            arguments.team
        )
    elif arguments.command == "recommend":
        show_recommendations(
            arguments.limit
        )
    elif arguments.command == "targets":
        show_targets(
            arguments.limit
        )    

if __name__ == "__main__":
    main()