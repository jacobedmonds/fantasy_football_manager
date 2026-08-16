import re
import unicodedata


def normalize_name(name):
    """
    Converts player names into a normalized format for matching.
    Example:
    "Ja'Marr Chase"
        ↓
    "jamarrchase" 
    """

    name = unicodedata.normalize("NFKD", name)
    name = name.encode("ascii", "ignore").decode("ascii")

    name = name.lower()
    name = re.sub(r"[^a-z0-9]", "", name)

    return name

