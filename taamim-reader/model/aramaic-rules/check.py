#!/usr/bin/env python3
"""Lists the places where a mark's letter and the Aramaic don't agree, for a person to look at. It changes nothing.

    python3 check.py --onqelos FOLDER --readings hint448.json hint19.json --list flagged.json
    python3 check.py --onqelos FOLDER --answers review.json

FOLDER holds onk_Genesis.json and so on (see the main README). Only totals are printed. The list goes to the file
you name, and holds what the model read, so keep it from anyone who is still reviewing words, and never commit it.
"""
import argparse, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from rules import DAGESH, HOLAM, check, parse

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / 'aramaic-accuracy'))
import score

BOOKS = ('Genesis', 'Exodus', 'Leviticus', 'Numbers', 'Deuteronomy')
letters = lambda t: ''.join(c for c, _ in parse(t))


def bones(word):
    """The letters without the vowel letters vav and yod, except at the start"""
    return word[:1] + re.sub('[וי]', '', word[1:])


def respell(printed, word):
    """The printed vowels put on another spelling, when only a silent vav or yod is added or missing. None if that can't be done."""
    w, out, j = parse(printed), [], 0
    for k, c in enumerate(word):
        while j < len(w) and w[j][0] != c and out and w[j][0] in 'וי' and w[j][1] <= {HOLAM, DAGESH}:      # a vowel letter only the print has
            if w[j][0] == 'ו':
                out[-1][1].add(HOLAM if HOLAM in w[j][1] else '\u05BB')
            j += 1
        if j < len(w) and w[j][0] == c:
            out.append((c, set(w[j][1]))); j += 1
        elif c in 'וי' and out:
            out.append((c, set()))                                                                          # one only this spelling has
        else:
            return None
    return ''.join(c + ''.join(sorted(p)) for c, p in out) if j == len(w) else None


class Vowels:
    """The printed vowels of a review word, found by its verse and letters"""
    def __init__(self, folder):
        self.text = {b: json.loads((Path(folder) / f'onk_{b}.json').read_text(encoding='utf-8'))['text'] for b in BOOKS}

    def find(self, verse, word):
        """Every way the verse points these letters. Usually one. None when the print has another word."""
        book, place = verse.rsplit(' ', 1); c, v = map(int, place.split(':'))
        try:
            t = self.text[book][c - 1][v - 1]
        except (KeyError, IndexError):
            return []
        t = re.sub(r'<[^>]*>|\([^)]*\)|\[[^\]]*\]', ' ', t).replace('־', ' ')
        same = {x for x in t.split() if letters(x) == word}
        return sorted(same or {y for x in t.split() if bones(letters(x)) == bones(word) and (y := respell(x, word))})


def flag(forms, mark, letter):
    """The flag every pointing agrees on, or None. A word that fits one of them is not flagged."""
    f = [check(x, mark, letter) for x in forms]
    return f[0] if f and all(f) else None


def run(items, vowels, words):
    """items: (word id, mark, letter, sureness). Returns (counts, flagged)"""
    c, out, forms = Counter(), [], {}
    for i, mark, letter, sure in items:
        w = words[i]
        if i not in forms:
            forms[i] = vowels.find(w['v'], w['t'])
        c['marks'] += 1
        if not forms[i]:
            c['no vowels found'] += 1; continue
        f = flag(forms[i], mark, letter); c[f.level if f else 'fits'] += 1
        if f:
            out.append(dict(id=i, verse=w['v'], word=w['t'], vowels=forms[i], mark=mark, letter=letter, look_at=f.letter, level=f.level, why=f.why, sureness=sure))
    return c, out


def say(title, c, out=print):
    n = c['marks'] - c['no vowels found']; out(title)
    for k, t in (('fits', 'fit the Aramaic'), ('misplaced', 'are on a letter that cannot carry them'), ('unusual', 'are on a syllable that is not usually stressed')):
        out(f'  {c[k]:5d}  {100 * c[k] / max(1, n):5.1f}%  {t}')
    out(f'  {c["no vowels found"]:5d}          not checked: the printed vowels were not found')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--onqelos', required=True); p.add_argument('--readings', nargs='*', default=[]); p.add_argument('--answers')
    p.add_argument('--list', help='write the flagged words to this file. Keep it private.'); p.add_argument('--words', default=score.WORDS)
    a = p.parse_args(argv)
    words = {w['id']: w for w in json.loads(Path(a.words).read_text(encoding='utf-8'))['words']}; ids = {w['o']: w['id'] for w in words.values() if 'o' in w}
    vowels, listed = Vowels(a.onqelos), []
    for path in a.readings:
        for kind in ('picture', 'with_hint'):
            rows = [(ids.get(k['id'], k['id']), m['mark'], m['letter'], k.get('sureness')) for k in json.loads(Path(path).read_text(encoding='utf-8')) for m in k.get(kind, [])]
            c, f = run(rows, vowels, words); say(f'{Path(path).name}, {"picture only" if kind == "picture" else "with the Hebrew hint"}', c); listed += [dict(x, source=kind) for x in f]
    if a.answers:
        rows = [(x.word, m, k, None) for x in score.load_answers(a.answers)[0] if x.word in words for k, m in sorted(x.placed or ())]
        say("Reviewers' choice of letter (no answer is changed or left out of any score)", run(rows, vowels, words)[0])
    if a.list:
        Path(a.list).write_text(json.dumps(listed, ensure_ascii=False, indent=0), encoding='utf-8')


if __name__ == '__main__':
    main()
