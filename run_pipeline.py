from python_engine.paths import (
    ADP_RAW,
    PLAYER_VALUES,
)

from python_engine.scripts.download_players import (
    main as download_players,
)

from python_engine.scripts.create_player_dataset import (
    main as create_player_dataset,
)

from python_engine.scripts.clean_adp import (
    main as clean_adp,
)

from python_engine.scripts.build_master_dataset import (
    main as build_master_dataset,
)

from python_engine.scripts.download_projections import (
    main as download_projections,
)

from python_engine.scripts.clean_projections import (
    main as clean_projections,
)

from python_engine.scripts.merge_projections import (
    main as merge_projections,
)

from python_engine.analytics.calculate_vor import (
    main as calculate_vor,
)


def run_step(number, total, name, function):
    print()
    print("=" * 60)
    print(f"[{number}/{total}] {name}")
    print("=" * 60)
    function()


def main():
    print()
    print("=" * 60)
    print("FANTASY FOOTBALL DATA PIPELINE")
    print("=" * 60)
    # FantasyPros is currently our one manual source.
    if not ADP_RAW.exists():
        raise FileNotFoundError(
            "\nFantasyPros ADP file not found.\n\n"
            f"Expected:\n{ADP_RAW}\n\n"
            "Download the current FantasyPros ADP CSV "
            "and save it as datasets/adp.csv."
        )
    steps = [
        (
            "Download Sleeper player data",
            download_players,
        ),
        (
            "Create fantasy player dataset",
            create_player_dataset,
        ),
        (
            "Clean FantasyPros ADP",
            clean_adp,
        ),
        (
            "Build master player dataset",
            build_master_dataset,
        ),
        (
            "Download CBS projections",
            download_projections,
        ),
        (
            "Clean CBS projections",
            clean_projections,
        ),
        (
            "Merge projections",
            merge_projections,
        ),
        (
            "Calculate draft values and tiers",
            calculate_vor,
        ),      
    ]

    try:
        for index, (name, function) in enumerate(
            steps,
            start=1
        ):
            run_step(
                index,
                len(steps),
                name,
                function,
            )
    except Exception as error:
        print()
        print("PIPELINE FAILED")
        print("-" * 60)
        print(error)
        raise

    print()
    print("=" * 60)
    print("PIPELINE COMPLETE ✓")
    print("=" * 60)

    print()
    print("Final dataset:")
    print(PLAYER_VALUES)


if __name__ == "__main__":
    main()