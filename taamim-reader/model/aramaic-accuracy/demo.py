#!/usr/bin/env python3
"""Runs score.py on made-up answers and made-up readings, so it can be tried without any private file. The figures mean nothing."""
import json, random, sys, tempfile
from pathlib import Path
import score

MARKS = ['NONE', 'TIPEHA', 'MERKHA', 'MUNAH', 'ETNACHTA', 'ZAQEF_QATAN', 'PASHTA', 'QADMA', 'MAHAPAKH', 'REVIA', 'TEVIR', 'GERESH', 'SEGOL']
SPLIT = {'MERKHA': ['MERKHA', 'MERKHA_ONLY', 'METEG'], 'PASHTA': ['PASHTA', 'QADMA_AZLA'], 'QADMA': ['QADMA', 'QADMA_AZLA']}


def make(folder, model=.85, person=.95, people=4, each=400, seed=1):
    """Writes the files with known error rates: the model right on `model` of words, each person on `person`."""
    rnd = random.Random(seed); words = json.loads(score.WORDS.read_text(encoding='utf-8'))['words']; folder = Path(folder)
    wrong = lambda m: rnd.choice([x for x in MARKS if score.merged(x) != score.merged(m)])
    truth = {w['id']: (rnd.choice(MARKS), rnd.randrange(len(w['t']))) for w in words}; h448, h19, key = [], [], []
    for w in words:
        m, k = truth[w['id']]; ok = rnd.random() < model; r = m if ok else wrong(m); form = lambda x: [dict(letter=k, mark=x)] if x != 'NONE' else []
        hint = m if not ok and rnd.random() < .3 else r
        (h19 if 'o' in w else h448).append(dict(id=w.get('o', w['id']), picture=form(r), with_hint=form(hint), sureness=round(rnd.uniform(.8, 1) if ok else rnd.uniform(.4, .95), 3), flag=''))
        key.append(dict(id=w['id'], model=[r] if r != 'NONE' else [], siteraw=[m] if rnd.random() < .6 else [], conf=.9))
    rows = []
    for p in range(people):
        for w in rnd.sample(words, each):
            m, k = truth[w['id']]; m = m if rnd.random() < person else wrong(m); x = rnd.random()
            v = 'UNCLEAR' if x < .03 else 'CROP' if x < .04 else rnd.choice(SPLIT.get(m, [m]))
            rows.append([p, w['id'], v + ('*' if rnd.random() < .02 else ''), str(k) if v not in ('NONE', 'UNCLEAR', 'CROP') and rnd.random() < .8 else None, '2027-01-01T00:00:00.000Z'])
    files = dict(review=dict(reviewers=[dict(name=f'Made-up {p + 1}', first='') for p in range(people)], answers=rows, notes=[]), key=key, hint448=h448, hint19=h19)
    for n, d in files.items():
        (folder / f'{n}.json').write_text(json.dumps(d, ensure_ascii=False), encoding='utf-8')
    return {n: str(folder / f'{n}.json') for n in files}


if __name__ == '__main__':
    with tempfile.TemporaryDirectory() as t:
        f = make(t); print('MADE-UP ANSWERS AND READINGS. These figures say nothing about the real model.\n'); sys.stdout.flush()
        score.main(['--answers', f['review'], '--readings', f['hint448'], f['hint19'], f['key']])
