import re
import unicodedata


def normalize_name(name):
    """
    Normalize player names for cross-source matching.

    Removes:
    - capitalization differences
    - punctuation
    - accents
    - common generational suffixes
    """

    if not name:
        return ""

    name = unicodedata.normalize(
        "NFKD",
        name
    )

    name = name.encode(
        "ascii",
        "ignore"
    ).decode("ascii")

    name = name.lower().strip()

    # Remove common name suffixes.
    name = re.sub(
        r"\s+(jr|sr|ii|iii|iv|v)\.?$",
        "",
        name
    )

    # Remove remaining punctuation/spaces.
    name = re.sub(
        r"[^a-z0-9]",
        "",
        name
    )

    return name