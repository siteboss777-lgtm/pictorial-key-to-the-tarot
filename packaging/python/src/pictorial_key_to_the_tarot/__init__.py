"""A. E. Waite's *The Pictorial Key to the Tarot* (1910) as data.

>>> from pictorial_key_to_the_tarot import cards, card
>>> len(cards())
78
>>> card("The Fool")["upright"].split(",")[0]
'Folly'
"""
import json
from functools import lru_cache
from importlib.resources import files

__all__ = ["cards", "recurrences", "celtic_cross", "card"]
__version__ = "1.0.0"


@lru_cache(maxsize=None)
def _load(name):
    text = files(__name__).joinpath("data", f"{name}.jsonl").read_text(encoding="utf-8")
    return tuple(json.loads(line) for line in text.splitlines() if line.strip())


def cards():
    """The 78 cards: id, name, arcana, number, suit, rank, description, upright, reversed, ..."""
    return [dict(c) for c in _load("cards")]


def recurrences():
    """Waite's 84 rules for repeated cards in a spread, e.g. four Kings upright = "great honour"."""
    return [dict(r) for r in _load("recurrences")]


def celtic_cross():
    """The ten positions of the Celtic Cross spread in Waite's wording."""
    return [dict(p) for p in _load("celtic_cross")]


def card(query):
    """Find a card by id ("ace-of-cups") or name ("Ace of Cups"), case-insensitive; None if not found."""
    q = str(query).strip().lower()
    for c in _load("cards"):
        if c["id"] == q or c["name"].lower() == q:
            return dict(c)
    return None
