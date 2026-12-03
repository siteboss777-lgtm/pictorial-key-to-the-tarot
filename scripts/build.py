"""Build the structured dataset from A. E. Waite's "The Pictorial Key to the Tarot" (1910).

    python3 scripts/build.py

Downloads Parts II and III of the Wikisource transcription into source/ (once),
then writes data/cards, data/recurrences and data/celtic_cross as JSONL and CSV.
Standard library only.
"""

import csv
import json
import re
import urllib.request
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SOURCE = ROOT / 'source'
DATA = ROOT / 'data'
WIKISOURCE = 'https://en.wikisource.org/w/index.php?title=The_Pictorial_Key_to_the_Tarot/{}&action=render'
PB = '⟦PB⟧'  # marks a page boundary of the printed book

SUITS = ['Wands', 'Cups', 'Swords', 'Pentacles']
RANKS = ['Ace', 'Two', 'Three', 'Four', 'Five', 'Six', 'Seven', 'Eight', 'Nine', 'Ten',
         'Page', 'Knight', 'Queen', 'King']
ROMAN = ['0', 'I', 'II', 'III', 'IV', 'V', 'VI', 'VII', 'VIII', 'IX', 'X', 'XI', 'XII', 'XIII',
         'XIV', 'XV', 'XVI', 'XVII', 'XVIII', 'XIX', 'XX', 'XXI']


# --- source --------------------------------------------------------------------------------

def fetch(part: str) -> str:
    path = SOURCE / f'{part}.html'
    if not path.exists():
        SOURCE.mkdir(exist_ok=True)
        req = urllib.request.Request(WIKISOURCE.format(part), headers={'User-Agent': 'dataset-builder/1.0'})
        path.write_bytes(urllib.request.urlopen(req, timeout=60).read())
    return path.read_text(encoding='utf-8')


class Blocks(HTMLParser):
    """Rendered Wikisource HTML -> text blocks. Italics become _x_; page numbers become PB."""

    BLOCK = {'p', 'div', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'li', 'tr', 'br', 'dd', 'dt', 'table'}
    SKIP = ('pagenum', 'mw-editsection', 'reference', 'noprint', 'ws-noexport')

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.cur, self.stack, self.skip = [], [], [], 0

    def flush(self):
        text = ' '.join(''.join(self.cur).split())
        if text:
            self.out.append(text)
        self.cur = []

    def handle_starttag(self, tag, attrs):
        cls = dict(attrs).get('class') or ''
        if 'ws-pagenum' in cls and not self.skip:
            self.cur.append(PB)  # no padding: a page can break inside a hyphenated word
        skipping = any(c in cls for c in self.SKIP) or tag in ('style', 'script', 'sup')
        self.stack.append((tag, skipping))
        if skipping:
            self.skip += 1
        elif not self.skip:
            if tag in self.BLOCK:
                self.flush()
            if tag in ('i', 'em'):
                self.cur.append('_')

    def handle_endtag(self, tag):
        while self.stack:
            t, skipping = self.stack.pop()
            if skipping:
                self.skip -= 1
            if t == tag:
                break
        if self.skip:
            return
        if tag in ('i', 'em'):
            self.cur.append('_')
        if tag in self.BLOCK:
            self.flush()

    def handle_data(self, data):
        if not self.skip:
            self.cur.append(data)


def blocks(html: str) -> list[str]:
    """Text blocks with paragraphs split by an inserted plate page joined back together."""
    p = Blocks()
    p.feed(html)
    p.flush()
    out = []
    for b in p.out:
        starts_after_break = b.startswith(PB)
        b = ' '.join(b.replace(PB, '').split())
        if not b:
            continue
        # A plate (a full-page card picture) closes the paragraph around it in the
        # rendered HTML. If the text before it stops mid-sentence, it continues here.
        if starts_after_break and out and not re.search(r'[.!?:;”"’)\]—]$', out[-1]):
            out[-1] += ' ' + b
        else:
            out.append(b)
    return out


def clean(text: str) -> str:
    text = re.sub(r'_([^_]*)_', r'\1', text)  # italics markers
    text = text.replace('_', '').replace('­', '')  # soft hyphens from the transcription
    text = re.sub(r'\s+', ' ', text).strip()
    return re.sub(r'\s+([,.;:!?])', r'\1', text)


def split_meanings(text: str) -> tuple[str, str]:
    """'Upright text. _Reversed:_ reversed text' -> (upright, reversed)."""
    # Printed once as "Reversed;" (Four of Pentacles).
    parts = re.split(r'_Reversed[:;]?_[:;]?', text, maxsplit=1)
    return clean(parts[0]).rstrip(), clean(parts[1]) if len(parts) > 1 else ''


def slug(name: str) -> str:
    return re.sub(r'[^a-z0-9]+', '-', name.lower()).strip('-')


def section(bl: list[str], start: str, end: str) -> list[str]:
    i = next(k for k, b in enumerate(bl) if b.upper().startswith(start.upper()))
    j = next(k for k in range(i + 1, len(bl)) if bl[k].upper().startswith(end.upper()))
    return bl[i + 1:j]


# --- Part II: the Greater Arcana, described ------------------------------------------------

def greater_descriptions(bl: list[str]) -> dict[int, tuple[str, list[str]]]:
    """Number -> (title as printed, paragraphs) from Part II § 2."""
    body = section(bl, 'THE TRUMPS MAJOR AND THEIR INNER SYMBOLISM', '§ 3')
    cards, number, i = {}, None, 0
    while i < len(body):
        b = body[i]
        if b in ROMAN:
            number = ROMAN.index(b)
            i += 1
            if body[i] == 'ZERO':  # the Fool: "0", "ZERO", "The Fool"
                i += 1
            cards[number] = (body[i], [])
        elif number is not None:
            cards[number][1].append(b)
        i += 1
    return cards


# --- Part III ------------------------------------------------------------------------------

def lesser_cards(bl: list[str]) -> list[dict]:
    body = section(bl, 'THE SUIT OF WANDS', '§ 3')
    suit, cards = 'Wands', []
    for b in body:
        m = re.match(r'^THE SUIT OF (\w+)$', b)
        if m:
            suit = m.group(1).title()
        elif b.upper() in (s.upper() for s in SUITS):
            continue  # running suit label above each card
        elif b in RANKS:
            cards.append({'suit': suit, 'rank': b, 'text': []})
        elif b.startswith('Such are the intimations of the Lesser Arcana'):
            break  # Waite's closing remark on the suits
        else:
            cards[-1]['text'].append(b)
    out = []
    for c in cards:
        text = ' '.join(c['text'])
        if '_Divinatory Meaning' in text:
            desc, meanings = re.split(r'_Divinatory Meanings?:?_:?', text, maxsplit=1)
        else:
            desc, meanings = text, ''
        upright, reversed_ = split_meanings(meanings)
        out.append({**c, 'description': clean(desc), 'upright': upright, 'reversed': reversed_})
    return out


def greater_meanings(bl: list[str]) -> dict[int, tuple[str, str, str]]:
    """Number -> (name as listed, upright, reversed) from Part III § 3."""
    body = section(bl, 'THE GREATER ARCANA AND THEIR DIVINATORY MEANINGS', '§ 4')
    out = {}
    for b in body:
        m = re.match(r'^(\d+|Zero)\. (.+?)\.—(.*)$', b)
        if m:
            number = 0 if m.group(1) == 'Zero' else int(m.group(1))
            out[number] = (m.group(2), *split_meanings(m.group(3)))
    return out


def additional_meanings(bl: list[str]) -> dict[tuple[str, str], tuple[str, str]]:
    """(suit, rank) -> (upright, reversed) from Part III § 4."""
    body = section(bl, 'SOME ADDITIONAL MEANINGS OF THE LESSER ARCANA', '§ 5')
    suit, out = None, {}
    for b in body:
        m = re.match(r'^(?:(Wands|Cups|Swords|Pentacles)\. )?_(\w+)_\.—(.*)$', b)
        if not m:
            continue
        suit = m.group(1) or suit
        out[(suit, m.group(2))] = split_meanings(m.group(3))
    return out


def recurrences(bl: list[str]) -> list[dict]:
    body = section(bl, 'THE RECURRENCE OF CARDS IN DEALING', '§ 6')
    position, rows = 'upright', []
    plural = {r + ('es' if r == 'Six' else 's'): r for r in RANKS}
    for b in body:
        if b == 'Reversed':
            position = 'reversed'
        for count, ranks, meaning in re.findall(r'(\d) (\w+) = ([^;]+)', b):
            rows.append({'rank': plural[ranks], 'count': int(count), 'position': position,
                         'meaning': clean(meaning).rstrip('.')})
    return rows


def celtic_cross(bl: list[str]) -> list[dict]:
    body = section(bl, 'An Ancient Celtic Method of Divination', '§ 8')
    names = {}
    for b in body:
        m = re.match(r'^(?:\{ )?(\d+)\. (.+?)\.?$', b)
        if m and len(b) < 40:
            names[int(m.group(1))] = m.group(2)
    keys = {1: 'First Card', 2: 'Second Card', 3: 'Third Card', 4: 'Fourth Card', 5: 'Fifth Card',
            6: 'Sixth Card', 7: 'Seventh Card', 8: 'Eighth Card', 9: 'Ninth Card', 10: 'The Tenth'}
    rows = []
    for n, key in keys.items():
        text = next(b for b in body if key in b and len(b) > 40)
        rows.append({'position': n, 'name': names[n], 'text': clean(text)})
    return rows


# --- output --------------------------------------------------------------------------------

def write(name: str, rows: list[dict], list_fields=()) -> None:
    fields = list(rows[0].keys())
    with open(DATA / f'{name}.jsonl', 'w', encoding='utf-8') as fj, \
         open(DATA / f'{name}.csv', 'w', encoding='utf-8', newline='') as fc:
        w = csv.DictWriter(fc, fieldnames=[f for f in fields])
        w.writeheader()
        for r in rows:
            fj.write(json.dumps(r, ensure_ascii=False) + '\n')
            w.writerow({k: ('\n\n'.join(v) if k in list_fields else v) for k, v in r.items()})


def main() -> None:
    p2, p3 = blocks(fetch('Part_2')), blocks(fetch('Part_3'))
    described = greater_descriptions(p2)
    meant = greater_meanings(p3)
    extra = additional_meanings(p3)

    cards = []
    for n in range(22):
        title, pars = described[n]
        listed, upright, reversed_ = meant[n]
        cards.append({
            'id': slug(title.split(',')[0]),
            'name': clean(title),
            'arcana': 'major',
            'number': n,
            'suit': None,
            'rank': None,
            'description': '\n\n'.join(clean(p) for p in pars),
            'upright': upright,
            'reversed': reversed_,
            'additional_upright': '',
            'additional_reversed': '',
            'name_in_meanings': clean(listed),
        })
    for c in sorted(lesser_cards(p3), key=lambda c: (SUITS.index(c['suit']), RANKS.index(c['rank']))):
        name = f"{c['rank']} of {c['suit']}"
        add_up, add_rev = extra.get((c['suit'], c['rank']), ('', ''))
        cards.append({
            'id': slug(name),
            'name': name,
            'arcana': 'minor',
            'number': RANKS.index(c['rank']) + 1,
            'suit': c['suit'],
            'rank': c['rank'],
            'description': c['description'],
            'upright': c['upright'],
            'reversed': c['reversed'],
            'additional_upright': add_up,
            'additional_reversed': add_rev,
            'name_in_meanings': '',
        })

    DATA.mkdir(exist_ok=True)
    write('cards', cards)
    rec = recurrences(p3)
    write('recurrences', rec)
    cc = celtic_cross(p3)
    write('celtic_cross', cc)
    print(f'cards: {len(cards)}  recurrences: {len(rec)}  celtic cross positions: {len(cc)}  '
          f'additional meanings: {len(extra)}')


if __name__ == '__main__':
    main()
