#!/usr/bin/env python3
"""How well the model reads the Aramaic words, and how often reviewers agree with each other.

    python3 score.py --answers review.json --readings key.json hint448.json hint19.json

It prints totals only: no names (unless --names), no word ids, and never what the model read on a given word.
Every answer is counted somewhere in the report. None is dropped. See README.md for the rules.
"""
import argparse, json, math, sys
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

WORDS = Path(__file__).resolve().parents[2] / 'review-site/public/words.json'

# Joseph's names for the marks, as on the site. The merged marks have one name each.
NAMES = {
    'NONE': 'No mark', 'TIPEHA': 'Ṭarḥa', 'MERKHA': 'Maʼarikh, meteg or silluq', 'MUNAH': 'Shofar holekh',
    'ETNACHTA': 'Atnaḥ', 'ZAQEF_QATAN': 'Zaqef qaṭon', 'QADMA_AZLA': 'Qadma or azla', 'MAHAPAKH': 'Shofar mehuppakh',
    'REVIA': 'Raḇiyaʻ', 'TEVIR': 'Teḇir', 'DARGA': 'Darga', 'GERESH': 'Gerish', 'GERSHAYIM': 'Shene gerishin',
    'ZAQEF_GADOL': 'Zaqef gadol', 'YETIV': 'Yetiḇ', 'TELISHA_QETANA': 'Talsa (Up)', 'TELISHA_GEDOLA': 'Talsa (Down)',
    'SEGOL': 'Segolta', 'ZARQA': 'Zarqa', 'PAZER': 'Pazer gadol', 'OTHER': 'Another mark',
}
# Codes that count as one mark. The last group had no button at first and was stored as OTHER, and the model has no class for it.
MERGE = {'MERKHA_ONLY': 'MERKHA', 'METEG': 'MERKHA', 'SILLUQ': 'MERKHA', 'PASHTA': 'QADMA_AZLA', 'QADMA': 'QADMA_AZLA',
         'SHALSHELET': 'OTHER', 'MERKHA_KEFULA': 'OTHER', 'QARNEY_PARA': 'OTHER', 'PAZER_GADOL': 'OTHER', 'YERAH': 'OTHER'}
# The first models had no class for these and read them as OTHER.
LATER_CLASSES = {'SEGOL', 'ZARQA', 'GERSHAYIM', 'TELISHA_GEDOLA', 'YETIV', 'PAZER'}
NO_MARK_GIVEN = {'UNCLEAR', 'CROP'}
PICTURE, HINT, KEY, SITE = 'Picture only', 'With the Hebrew hint', 'Model in key.json', 'Old site (copied from Hebrew)'
CLEAR = .8   # the sureness above which the hint never overrules the picture


def merged(mark):
    return MERGE.get(mark, mark)


class Answer:
    """One person's answer on one word. marks is None for 'unclear' and 'wrong word shown'."""
    def __init__(self, who, word, value, letters=None, maqaf=False):
        self.who, self.word, self.value = who, word, value
        self.maqaf = bool(maqaf)                   # the person saw a maqqaf after the word. False means not said.
        self.seen = value.endswith('*')            # given after opening the results
        self.code = value.removesuffix('*')
        codes = [] if self.code == 'NONE' else self.code.split('+')
        self.marks = None if self.code in NO_MARK_GIVEN else frozenset(map(merged, codes))
        at = (letters or '').split('+')
        self.placed = None                         # {(letter, mark)}, only when every mark has a letter
        if self.marks and len(at) == len(codes) and all(x.isdecimal() for x in at):
            self.placed = frozenset((int(x), merged(c)) for x, c in zip(at, codes))

    @property
    def scored(self):
        return self.marks is not None and not self.seen


class Reading:
    """One reading of one word, by the model or copied from the Hebrew."""
    def __init__(self, marks, placed=None, sure=None):
        self.marks, self.placed, self.sure = frozenset(merged(m) for m in marks if m != 'NONE'), placed, sure


class Source:
    """All the readings of one kind, by word id."""
    def __init__(self, readings):
        self.by = readings
        self.coarse = not any(r.marks & LATER_CLASSES for r in readings.values())

    def matches(self, word, marks):
        r = self.by[word].marks
        if self.coarse and 'OTHER' in r:           # "a rare mark" is the most this model can say
            marks = frozenset('OTHER' if m in LATER_CLASSES else m for m in marks)
        return r == marks


# ---------- reading the files ----------

def load_answers(path):
    """Any of the site's three downloads: api/review, answers.jsonl, or the hourly backup copy. Returns (answers, names)."""
    text = Path(path).read_text(encoding='utf-8')
    try:
        d = json.loads(text)
    except json.JSONDecodeError:
        d = [json.loads(line) for line in text.splitlines() if line.strip()]
    if isinstance(d, dict) and 'word' in d:        # answers.jsonl with a single line
        d = [d]
    if isinstance(d, list):
        names = {r['reviewer']: r.get('name') for r in d}
        rows = [(r['reviewer'], r['word'], r['value'], r.get('letters'), r.get('maqaf')) for r in d]
    elif d.get('format') == 'marks-check-copy-1':
        names = {r['id']: r['name'] for r in d['reviewers']}
        joined = {(r['id'], n[0]) for r in d['reviewers'] for n in json.loads(r.get('notes') or '[]') if len(n) > 4 and n[4]}
        rows = [(r['id'], a[0], a[1], a[3] if len(a) > 3 else None, (r['id'], a[0]) in joined) for r in d['reviewers'] for a in json.loads(r['answers'])]
        if len(rows) != d['counts']['answers']:
            raise ValueError(f"{path} is incomplete: it holds {len(rows)} answers but says {d['counts']['answers']}")
    elif 'reviewers' in d and 'answers' in d:
        names = {i: r['name'] for i, r in enumerate(d['reviewers'])}
        joined = {(n[0], n[1]) for n in d.get('notes', []) if len(n) > 5 and n[5]}
        rows = [(*a[:4], (a[0], a[1]) in joined) for a in d['answers']]
    else:
        raise ValueError(f'{path} is not a download from the review site')
    twice = [k for k, n in Counter(r[:2] for r in rows).items() if n > 1]
    if twice:
        raise ValueError(f'{path} has {len(twice)} answers twice for the same person and word. Use one download, not several joined together.')
    return [Answer(*r) for r in rows], names


def load_readings(paths, words):
    """key.json gives the model and the old site. hint448.json and hint19.json give the picture alone and with the hint."""
    ids = {w['o']: w['id'] for w in words if 'o' in w}; known = {w['id'] for w in words}; out = defaultdict(dict)
    for path in paths:
        for k in json.loads(Path(path).read_text(encoding='utf-8')):
            word = ids.get(k['id'], k['id'])
            if word not in known:
                raise ValueError(f"{path} has a word that is not in the word list: {k['id']}")
            if 'picture' in k:
                new = {}
                for name, field in ((PICTURE, 'picture'), (HINT, 'with_hint')):
                    placed = frozenset((m['letter'], merged(m['mark'])) for m in k[field])
                    new[name] = Reading([m['mark'] for m in k[field]], placed, k.get('sureness'))
            elif 'model' in k:
                new = {KEY: Reading(k['model'], sure=k.get('conf'))}
                if 'siteraw' in k:
                    new[SITE] = Reading(k['siteraw'])
            else:
                raise ValueError(f'{path} is not a file of readings')
            for name, r in new.items():
                if word in out[name]:
                    raise ValueError(f'{path} repeats a word that was already read: {k["id"]}')
                out[name][word] = r
    return {n: Source(out[n]) for n in (PICTURE, HINT, KEY, SITE) if n in out}


def group(w):
    if w is None:
        return 'Not in the word list'
    if w.get('b') == '19':
        return 'Vat.ebr.19, test words' if w.get('s') else 'Vat.ebr.19, other words'
    return 'Vat.ebr.448, test words' if int(w['id'][1:]) <= 200 else 'Vat.ebr.448, other words'


# ---------- counting ----------

def by_word(answers):
    d = defaultdict(list)
    for a in answers:
        d[a.word].append(a)
    return d


def top_answer(answers):
    """The most common set of marks, or None when two are equally common."""
    c = Counter(a.marks for a in answers).most_common(2)
    return None if len(c) > 1 and c[0][1] == c[1][1] else c[0][0]


def wilson(k, n, z=1.96):
    """95% range for a share"""
    p = k / n; d = 1 + z * z / n; mid = (p + z * z / (2 * n)) / d; half = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return max(0, mid - half), min(1, mid + half)


def accuracy(answers, source):
    """Against the most common answer on each word, and against every answer."""
    s = dict(words=0, right=0, tied=0, answers=0, same=0, unread=0)
    for word, l in by_word(a for a in answers if a.scored).items():
        if word not in source.by:
            s['unread'] += len(l); continue
        s['answers'] += len(l); s['same'] += sum(source.matches(word, a.marks) for a in l)
        top = top_answer(l)
        if top is None:
            s['tied'] += 1
        else:
            s['words'] += 1; s['right'] += source.matches(word, top)
    return s


def agreement(answers):
    """Between reviewers, on words that two or more of them answered with a mark or 'no mark'."""
    many = {w: l for w, l in by_word(a for a in answers if a.scored).items() if len(l) > 1}
    s = dict(words=len(many), all_same=0, pairs=0.0, alpha=None, placed=0, same_place=0)
    if not many:
        return s
    total, disagree = Counter(), 0.0
    for l in many.values():
        c = Counter(a.marks for a in l); n = len(l); same = sum(k * (k - 1) for k in c.values())
        s['all_same'] += len(c) == 1; s['pairs'] += same / (n * (n - 1)) / len(many)
        total += c; disagree += (n * (n - 1) - same) / (n - 1)
        for a, b in combinations(l, 2):
            if a.marks == b.marks and a.placed and b.placed:
                s['placed'] += 1; s['same_place'] += a.placed == b.placed
    N = sum(total.values()); chance = N * N - sum(k * k for k in total.values())
    if chance:                                     # Krippendorff's alpha: 1 = always agree, 0 = no better than chance
        s['alpha'] = 1 - (disagree / N) / (chance / (N * (N - 1)))
    return s


def model_as_reviewer(answers, source):
    """On words with two or more reviewers: how often two of them agree, and how often the model agrees with one of them."""
    many = {w: l for w, l in by_word(a for a in answers if a.scored).items() if len(l) > 1 and w in source.by}
    if not many:
        return 0, 0, 0
    people = agreement([a for l in many.values() for a in l])['pairs']
    return len(many), people, sum(sum(source.matches(w, a.marks) for a in l) / len(l) for w, l in many.items()) / len(many)


def maqqaf(answers, source=None):
    """Words joined to the next one. A "no mark" there is expected. Without a maqqaf, the scribe may have left the mark out."""
    joined = [a for a in answers if a.maqaf]; none = [a for a in answers if a.scored and not a.marks]
    s = dict(answers=len(joined), words=len({a.word for a in joined}), none=sum(a.scored and not a.marks for a in joined), marked=sum(a.scored and bool(a.marks) for a in joined))
    s['other'] = s['answers'] - s['none'] - s['marked']; s['none_alone'] = len(none) - s['none']
    if source:
        for name, l in (('none', [a for a in none if a.maqaf]), ('none_alone', [a for a in none if not a.maqaf])):
            l = [a for a in l if a.word in source.by]; s[name + '_model'] = sum(source.matches(a.word, a.marks) for a in l), len(l)
    return s


# ---------- the report ----------

def pc(k, n):
    return f'{100 * k / n:.1f}%' if n else '-'


def table(head, rows, out):
    rows = [[str(x) for x in r] for r in [head, *rows]]; w = [max(len(r[i]) for r in rows) for i in range(len(head))]
    for r in rows:
        out('  ' + '  '.join(x.ljust(w[i]) if i == 0 else x.rjust(w[i]) for i, x in enumerate(r)).rstrip())


def say(marks):
    return ' and '.join(sorted(NAMES.get(m, m) for m in marks)) or NAMES['NONE']


def report(answers, names, words, sources, show_names=False, out=print):
    info = {w['id']: w for w in words}; scored = [a for a in answers if a.scored]; groups = defaultdict(list)
    for a in answers:
        groups[group(info.get(a.word))].append(a)
    out(f'ANSWERS: {len(answers)} from {len({a.who for a in answers})} reviewers, on {len({a.word for a in answers})} words. Each answer is on one line here:')
    unseen = [a for a in answers if not a.seen]
    table(['', 'Answers'], [
        ['A mark or "no mark" (compared below)', len(scored)],
        ['Unclear', sum(a.code == 'UNCLEAR' for a in unseen)],
        ['Wrong word shown', sum(a.code == 'CROP' for a in unseen)],
        ['Given after opening the results (kept apart)', len(answers) - len(unseen)]], out)
    odd = {m for a in answers if a.marks for m in a.marks} - set(NAMES)
    if odd:
        out(f'  Note: unknown mark codes, kept as they are and counted as their own mark: {", ".join(sorted(odd))}')
    if 'Not in the word list' in groups:
        out(f'  Note: {len(groups["Not in the word list"])} answers are on words that are not in the word list.')
    repeated = [n for n, k in Counter(names.get(w) for w in {a.who for a in answers}).items() if n and k > 1]
    if repeated:
        out(f'  Note: {len(repeated)} name(s) appear on more than one reviewer, perhaps one person on two devices. They are counted as different people.')

    out('\nREVIEWERS WITH EACH OTHER')
    g = agreement(answers)
    if not g['words']:
        out('  No word has two comparable answers yet.')
    else:
        rows = []
        for name, l in [*sorted(groups.items()), ('All words', answers)]:
            x = agreement(l)
            if x['words']:
                rows.append([name, x['words'], pc(x['all_same'], x['words']), pc(x['pairs'], 1), '-' if x['alpha'] is None else f'{x["alpha"]:.2f}'])
        table(['', 'Words with 2+', 'All agree', 'Two agree', 'Beyond chance'], rows, out)
        if g['placed']:
            out(f'  When two chose the same mark and both said which letter, it was the same letter {pc(g["same_place"], g["placed"])} of the time (pairs compared: {g["placed"]}).')
    mixed = sum(1 for l in by_word(unseen).values() if any(a.code == 'UNCLEAR' for a in l) and any(a.scored for a in l))
    if mixed:
        out(f'  On {mixed} words, one person said "unclear" and another gave an answer.')

    m = maqqaf(answers, next(iter(sources.values()), None))
    if m['answers']:
        out('\nWORDS WITH A MAQQAF (joined to the next word)')
        out(f'  Seen in {m["answers"]} answers, on {m["words"]} words: {m["none"]} with "no mark", {m["marked"]} with a mark as well, {m["other"]} not compared.')
        rows = [['"No mark", with a maqqaf', m['none']], ['"No mark", no maqqaf noted', m['none_alone']]]
        if sources:
            for r, k in zip(rows, ('none_model', 'none_alone_model')):
                r.append(pc(*m[k]))
        table(['', 'Answers', *([f'Also no mark: {next(iter(sources))}'] if sources else [])], rows, out)
        out('  With a maqqaf, the word needs no mark of its own. Without one, the scribe may have left the mark out, or the maqqaf was not noted: the button did not exist at first.')

    if not sources:
        out('\nNo readings were given, so the model is not scored.')
    for name, src in sources.items():
        out(f'\n{name.upper()}')
        rows = []
        for gname, l in [*sorted(groups.items()), ('All words', answers)]:
            s = accuracy(l, src)
            if s['words'] or s['answers'] or s['unread']:
                lo, hi = wilson(s['right'], s['words']) if s['words'] else (0, 0)
                rows.append([gname, s['words'], pc(s['right'], s['words']), f'{100 * lo:.0f}-{100 * hi:.0f}%' if s['words'] else '-', s['tied'], s['answers'], pc(s['same'], s['answers']), s['unread']])
        table(['', 'Words', 'Right', 'Likely range', 'Tied words', 'Answers', 'Same as model', 'No reading'], rows, out)
        n, people, model = model_as_reviewer(answers, src)
        if n:
            out(f'  On the {n} words with two or more reviewers, two people agree {pc(people, 1)} of the time, and this reading agrees with a person {pc(model, 1)} of the time.')
        read = [a for a in scored if a.word in src.by]
        same = [a for a in read if a.placed and src.by[a.word].placed is not None and src.matches(a.word, a.marks)]
        if same:
            out(f'  When the mark is the same and the person said which letter, it is the same letter {pc(sum(a.placed == src.by[a.word].placed for a in same), len(same))} of the time ({len(same)} answers).')
        for label, test in ((f'at least {CLEAR:.0%} sure', lambda s: s >= CLEAR), (f'less than {CLEAR:.0%} sure', lambda s: s < CLEAR)):
            s = accuracy([a for a in read if src.by[a.word].sure is not None and test(src.by[a.word].sure)], src)
            if s['words']:
                out(f'  When the picture model is {label}: right on {pc(s["right"], s["words"])} of {s["words"]} words.')
        late = [a for a in answers if a.seen and a.marks is not None and a.word in src.by]
        if late:
            out(f'  Answers given after opening the results, kept apart from all of the above: {pc(sum(src.matches(a.word, a.marks) for a in late), len(late))} of {len(late)} are the same as this reading.')
        if name == SITE or name != next(iter(sources)):   # the details are for the first reading only, to keep this short
            continue
        said, found, gave, right, wrong = Counter(), Counter(), Counter(), Counter(), Counter()
        for a in read:
            m = a.marks or {'NONE'}; r = src.by[a.word].marks or {'NONE'}; ok = src.matches(a.word, a.marks)
            said.update(m); gave.update(r); found.update(m if ok else m & r); right.update(r if ok else m & r)
            if not ok:
                wrong[say(a.marks), say(src.by[a.word].marks)] += 1
        out('  By mark, over every answer:')
        order = [*NAMES, *sorted(odd)]
        table(['Mark', 'People chose it', 'Model found it', 'Model chose it', 'People agreed'],
              [[NAMES.get(m, m), said[m], pc(found[m], said[m]), gave[m], pc(right[m], gave[m])] for m in order if said[m] or gave[m]], out)
        if wrong:
            out('  Most common differences:')
            table(['People said', 'Model read', 'Answers'], [[p, m, n] for (p, m), n in wrong.most_common(10)], out)

    if PICTURE in sources and HINT in sources:
        out('\nDOES THE HEBREW HINT HELP?')
        a, b = sources[PICTURE], sources[HINT]; fixed = broke = other = 0
        for w, l in by_word(x for x in scored if x.word in a.by and x.word in b.by).items():
            top = top_answer(l)
            if top is None or a.by[w].marks == b.by[w].marks:
                continue
            x, y = a.matches(w, top), b.matches(w, top); fixed += y and not x; broke += x and not y; other += not x and not y
        out(f'  The hint changed the mark on {fixed + broke + other} answered words: {fixed} became right, {broke} became wrong, {other} were wrong both ways.')
        n = fixed + broke
        if n:
            p = min(1, 2 * sum(math.comb(n, i) for i in range(min(fixed, broke) + 1)) / 2 ** n)
            out(f'  If the hint made no difference, a split at least this uneven would come up {"less than 0.1%" if p < .001 else f"{p:.1%}"} of the time.')

    out('\nBY REVIEWER (every answer counts the same, whoever gave it)')
    people = list(dict.fromkeys(a.who for a in answers)); rows = []; src = next(iter(sources.values()), None); words_ = by_word(scored)
    for i, who in enumerate(people, 1):
        mine = [a for a in answers if a.who == who]; ok = [a for a in mine if a.scored]
        pairs = [a.marks == b.marks for a in ok for b in words_[a.word] if b.who != who]
        r = [f'Reviewer {i}' + (f' ({names.get(who)})' if show_names else ''), len(mine), sum(a.code == 'UNCLEAR' for a in mine), pc(sum(pairs), len(pairs))]
        if src:
            read = [a for a in ok if a.word in src.by]; r.append(pc(sum(src.matches(a.word, a.marks) for a in read), len(read)))
        rows.append(r)
    table(['', 'Answers', 'Unclear', 'Agrees with others', *([f'Same as: {next(iter(sources))}'] if src else [])], rows, out)

    out('\nHOW TO READ THIS')
    out('  "Right" compares with the most common answer on each word. Tied words have none, so they count only under "Answers".')
    out('  "Two agree" is how often two people who answered the same word agree. "Beyond chance" is 1 when they always agree and 0 when it is no better than chance.')
    out('  Which letter a mark is on is not part of "Right". The Hebrew figure (94.6%) left it out too, but it told qadma from azla and skipped words with rare marks, so the two are only roughly comparable.')
    out('  Vat.ebr.448: the model never saw these pages. Vat.ebr.19: the current model trained on the Hebrew of these same pages, test pages too, but never on the Aramaic.')
    if sources and len({a.word for a in scored}) < 100:
        out('  Fewer than 100 words are answered so far, so these figures can still move a lot.')


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n')[0])
    p.add_argument('--answers', required=True, help="the site's api/review page, answers.jsonl, or a backup copy")
    p.add_argument('--readings', nargs='*', default=[], help='key.json, hint448.json and hint19.json, any of them')
    p.add_argument('--words', default=WORDS, help='the word list (default: the one in review-site)')
    p.add_argument('--names', action='store_true', help="show reviewers' names. Keep that output private.")
    a = p.parse_args(argv)
    try:
        words = json.loads(Path(a.words).read_text(encoding='utf-8'))['words']
        answers, names = load_answers(a.answers)
        report(answers, names, words, load_readings(a.readings, words), a.names)
    except (OSError, ValueError) as e:
        sys.exit(f'Stopped: {e}')


if __name__ == '__main__':
    main()
