#!/usr/bin/env python3
"""Tests the rules on text whose marks are known: the Aramaic of Daniel and Ezra, and the Hebrew Tora.

    npm pack morphhb@2.0.2 && tar xzf morphhb-2.0.2.tgz
    python3 prove.py package/wlc
"""
import sys, xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from rules import parse, syllables, stress
import unicodedata

NS = '{http://www.bibletechnologies.net/2003/OSIS/namespace}'
END, START, PASHTA = {0x592, 0x598, 0x5A9, 0x5AE}, {0x59A, 0x5A0}, 0x599
STRESS = set(range(0x591, 0x5AF)) - END - START - {PASHTA, 0x5A2}


def words(path):
    """(text, language). Where the margin corrects the written word, the margin's word is used, because the vowels belong to it."""
    for verse in ET.parse(path).getroot().iter(NS + 'verse'):
        out = []
        for e in verse:
            if e.tag == NS + 'w':
                out.append(e)
            elif e.tag == NS + 'note' and (r := e.find(NS + 'rdg')) is not None and r.get('type') == 'x-qere':
                n = len((e.findtext(NS + 'catchWord') or '-').split())
                out = out[:-n] + list(r.iter(NS + 'w'))
        for e in out:
            yield ''.join(e.itertext()).replace('/', ''), (e.get('morph') or '?')[0]


def marks(text):
    k, out = -1, []
    for ch in unicodedata.normalize('NFD', text):
        k += 'א' <= ch <= 'ת'
        if 0x591 <= ord(ch) <= 0x5AE:
            out.append((k, ord(ch)))
    return out


def run(folder, books, language):
    c, wrong = Counter(), Counter()
    for b in books:
        for text, lang in words(Path(folder) / f'{b}.xml'):
            m = marks(text)
            if lang != language or not m:
                continue
            w = parse(text); s = syllables(w)
            for k, x in m:
                if x in STRESS:
                    c['stress marks'] += 1; c['on the letter that opens a syllable'] += k in s
                elif x in END:
                    c['end marks'] += 1; c['on the last letter'] += k == len(w) - 1
                elif x in START:
                    c['start marks'] += 1; c['on the first letter'] += k == 0
            p = [k for k, x in m if x == PASHTA]; on = [k for k, x in m if x in STRESS]
            at = on[-1] if on else p[0] if len(p) > 1 else s[-1] if p and s else None    # a single pashta means the last syllable is stressed
            if at in s and len(s) > 1:
                e = stress(w); kind = 'one place expected' if e.sure else 'two places possible'
                c[kind] += 1; c[kind + ', and it is there'] += at in e.letters
                if not e.sure:
                    c['two places possible, and it is the likelier'] += at == e.letters[0]
                if at not in e.letters:
                    wrong[text] += 1
    return c, wrong


if __name__ == '__main__':
    folder = sys.argv[1] if len(sys.argv) > 1 else 'package/wlc'
    for name, books, lang in (('Aramaic of Daniel and Ezra', ['Dan', 'Ezra'], 'A'), ('Hebrew Tora', ['Gen', 'Exod', 'Lev', 'Num', 'Deut'], 'H')):
        c, wrong = run(folder, books, lang); print(name)
        for k, v in c.items():
            if lang == 'A' or not k.startswith(('one', 'two')):      # the stress endings are Aramaic ones
                print(f'  {v:6d}  {k}')
        if lang == 'A':
            print('  stressed elsewhere:', ' '.join(f'{w} {n}' for w, n in wrong.most_common()))
