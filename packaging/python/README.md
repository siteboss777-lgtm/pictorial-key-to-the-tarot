# pictorial-key-to-the-tarot

A. E. Waite's *The Pictorial Key to the Tarot* (1910) as ready-to-use data: all **78 cards** with Waite's upright and reversed meanings and his description of each design, his **84 rules for repeated cards** in a spread, and the **ten positions of the Celtic Cross**. No dependencies; the book is in the public domain and the data is CC0.

```sh
pip install pictorial-key-to-the-tarot
```

```python
from pictorial_key_to_the_tarot import cards, card, recurrences, celtic_cross

len(cards())                     # 78
card("The Fool")["upright"]      # 'Folly, mania, extravagance, intoxication, delirium, frenzy, bewrayment.'
card("ace-of-cups")["reversed"]  # Waite's reversed meaning
[r for r in recurrences() if r["rank"] == "King"]  # four Kings = 'great honour', ...
celtic_cross()[0]["name"]        # 'What covers him'
```

Data ships inside the package; no dependencies, no network.

## Fields

`cards`: `id`, `name`, `arcana` (`major`/`minor`), `number`, `suit`, `rank`, `description`, `upright`, `reversed`, `additional_upright`, `additional_reversed`, `name_in_meanings`.
`recurrences`: `rank`, `count`, `position` (`upright`/`reversed`), `meaning`.
`celtic_cross`: `position`, `name`, `text`.

Full documentation, known limitations and CSV files: [GitHub](https://github.com/siteboss777-lgtm/pictorial-key-to-the-tarot) · [Hugging Face](https://huggingface.co/datasets/npobognik/pictorial-key-to-the-tarot) · DOI [10.5281/zenodo.24793391](https://doi.org/10.5281/zenodo.24793391). Also for JavaScript: `npm install pictorial-key-to-the-tarot`.

## Content note

This is a 1910 fortune-telling text, kept unchanged as a historical document. Many meanings concern illness, death, ruin, lawsuits and marriage, and court cards are read as people of a given complexion. If you show it to people today, filter or reframe these parts. Modern, non-predictive meanings of every card are on [Mystika](https://mystika.today/tarot/card-meanings/) ([in Spanish](https://mystika.today/es/tarot/significado-de-las-cartas/)).

## License

The text (1910) is in the public domain. The structuring is dedicated to the public domain under CC0 1.0.
