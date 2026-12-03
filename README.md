---
license: cc0-1.0
language:
  - en
pretty_name: "Waite's The Pictorial Key to the Tarot (1910), structured"
size_categories:
  - n<1K
task_categories:
  - text-generation
  - text-retrieval
  - text-classification
tags:
  - tarot
  - tarot-cards
  - divination
  - folklore
  - public-domain
  - historical-text
  - 20th-century
configs:
  - config_name: cards
    default: true
    data_files: data/cards.jsonl
  - config_name: recurrences
    data_files: data/recurrences.jsonl
  - config_name: celtic_cross
    data_files: data/celtic_cross.jsonl
---

# Waite's *The Pictorial Key to the Tarot* (1910), structured

Arthur Edward Waite's *The Pictorial Key to the Tarot* (1910) is the book written to accompany the deck he designed with the artist Pamela Colman Smith, the deck behind most tarot cards printed today. This dataset turns the book's card chapters into structured data: **all 78 cards** with Waite's description of each picture and his divinatory meanings, upright and reversed, plus his "additional meanings" of the 56 minor cards, his table of **what repeated cards mean in a reading** (84 rows) and the ten positions of his **Celtic Cross** spread. About 11,000 words, in Waite's own wording.

The book is in the public domain. This dataset is released under **CC0 1.0**: use it for anything, no attribution required.

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24793391.svg)](https://doi.org/10.5281/zenodo.24793391)

## Why

Most card meanings repeated online and in deck booklets go back to this book, usually shortened, softened or mixed with later ideas. A structured copy makes it easy to check what Waite actually wrote for a card, to compare modern meanings against him, or to study the book itself: how often a card means a dark or fair person, money, marriage or loss.

## Files

| Config | File | Rows | One row is |
|---|---|---|---|
| `cards` (default) | `data/cards.jsonl`, `data/cards.csv` | 78 | a card: description and meanings |
| `recurrences` | `data/recurrences.jsonl`, `data/recurrences.csv` | 84 | what two, three or four cards of one rank mean when they turn up together |
| `celtic_cross` | `data/celtic_cross.jsonl`, `data/celtic_cross.csv` | 10 | a position of the Celtic Cross spread, as Waite explains it |

```python
from datasets import load_dataset

cards = load_dataset("npobognik/pictorial-key-to-the-tarot", "cards", split="train")
```

The same files are on GitHub: [siteboss777-lgtm/pictorial-key-to-the-tarot](https://github.com/siteboss777-lgtm/pictorial-key-to-the-tarot).

```python
import pandas as pd

base = "https://raw.githubusercontent.com/siteboss777-lgtm/pictorial-key-to-the-tarot/main/data"
cards = pd.read_json(f"{base}/cards.jsonl", lines=True)
```

### `cards`

| Field | Type | Description |
|---|---|---|
| `id` | string | URL-safe slug, unique (`the-magician`, `ten-of-swords`) |
| `name` | string | Card name; for the Major Arcana as titled in Part II (`Strength, or Fortitude`) |
| `arcana` | string | `major` or `minor` |
| `number` | int | Major Arcana: Waite's number, 0 (the Fool) to 21, with Strength 8 and Justice 11. Minor Arcana: 1 (Ace) to 10, then Page 11, Knight 12, Queen 13, King 14 |
| `suit` | string or null | `Wands`, `Cups`, `Swords`, `Pentacles`; null for the Major Arcana |
| `rank` | string or null | `Ace` … `Ten`, `Page`, `Knight`, `Queen`, `King`; null for the Major Arcana |
| `description` | string | Major Arcana: Waite's account of the card's picture and symbolism (Part II, § 2), paragraphs separated by a blank line. Minor Arcana: his short description of the picture (Part III, § 2) |
| `upright` | string | Divinatory meaning (Part III, § 2 for the Minor Arcana, § 3 for the Major Arcana) |
| `reversed` | string | Meaning when the card is reversed; empty for the Two of Cups, for which the book gives none |
| `additional_upright` | string | Minor Arcana only: "Some additional meanings of the Lesser Arcana" (Part III, § 4) |
| `additional_reversed` | string | The same, reversed, where given |
| `name_in_meanings` | string | Major Arcana only: the name used in the list of meanings (`Fortitude`) |

Example (abridged):

```json
{"id": "ten-of-swords", "name": "Ten of Swords", "arcana": "minor", "number": 10, "suit": "Swords", "rank": "Ten",
 "description": "A prostrate figure, pierced by all the swords belonging to the card.",
 "upright": "Whatsoever is intimated by the design; also pain, affliction, tears, sadness, desolation. It is not especially a card of violent death.",
 "reversed": "Advantage, profit, success, favour, but none of these are permanent; also power and authority."}
```

### `recurrences`

| Field | Type | Description |
|---|---|---|
| `rank` | string | `Ace` … `King` |
| `count` | int | 2, 3 or 4 cards of that rank in one reading |
| `position` | string | `upright` or `reversed` |
| `meaning` | string | `great honour`, `a good friend`, … |

### `celtic_cross`

| Field | Type | Description |
|---|---|---|
| `position` | int | 1–10, in the order the cards are laid |
| `name` | string | As labelled in Waite's diagram (`What crosses him`) |
| `text` | string | Waite's instruction and explanation for the position |

## How it was made

`scripts/build.py` (Python standard library only) downloads Parts II and III of the proofread Wikisource transcription of the 1910 edition and:

1. reads the Major Arcana descriptions from Part II and their meanings from the numbered list in Part III, § 3;
2. reads each Minor Arcana card from Part III, § 2, splitting it at "Divinatory Meanings" and "Reversed", and adds the extra meanings from § 4;
3. reads the tables of recurring cards (§ 5) and the Celtic Cross (§ 7);
4. joins paragraphs that the transcription splits around the full-page card plates, and words split across a page;
5. drops the italics mark-up and soft hyphens.

The wording is not corrected or modernised: spellings such as *shew* and *connexion* are kept.

## Known limitations

- **Two sources for the Major Arcana.** Part II describes the symbolism of each trump; Part III gives its fortune-telling meanings, which Waite himself calls "artificial and arbitrary" next to the symbolism. Both are kept, in `description` and `upright`/`reversed`.
- **The Two of Cups** has no reversed meaning in the book; the field is empty.
- **Images are not included.** Pamela Colman Smith's card designs are also in the public domain, but this dataset is text only.
- **Content.** This is a 1910 fortune-telling text. Many meanings concern illness, death, ruin, lawsuits and marriage, and court cards are read as people of a given complexion ("a dark man"). It is kept unchanged as a historical document. If you use it to generate text for people today, filter or reframe these parts.

## See also

- [Miller's Ten Thousand Dreams Interpreted (1901), structured](https://huggingface.co/datasets/npobognik/miller-dream-dictionary), a companion dataset from the same period.
- Modern meanings of all 78 cards on [Mystika](https://mystika.today/tarot/card-meanings/) ([in Spanish](https://mystika.today/es/tarot/significado-de-las-cartas/)).

## Citation

Archived on Zenodo: [10.5281/zenodo.24793391](https://doi.org/10.5281/zenodo.24793391) (all versions; v1.0 is [10.5281/zenodo.24793392](https://doi.org/10.5281/zenodo.24793392)).

```bibtex
@dataset{pictorial_key_to_the_tarot_structured,
  title     = {Waite's The Pictorial Key to the Tarot (1910), structured},
  author    = {{Mystika}},
  year      = {2026},
  publisher = {Zenodo},
  doi       = {10.5281/zenodo.24793391},
  url       = {https://doi.org/10.5281/zenodo.24793391}
}
```

## License

The original text (1910) is in the public domain. The structuring, the cleaning and the script are dedicated to the public domain under [CC0 1.0](LICENSE).
