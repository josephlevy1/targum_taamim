"""Which letter of an Aramaic word a mark can belong to. The reasons and the figures are in README.md.

    from rules import check
    check('עֶדְרִין', 'MAHAPAKH', 3)   ->  Flag(level='misplaced', letter=2, ...)   the yod can't carry it, the resh can

Words are given with their vowels, and letters are counted from 0, as on the review site.
A flag is only ever a question for a person. Nothing here changes a reading or an answer.
"""
import re, unicodedata
from collections import namedtuple

HIRIQ, TSERE, SEGOL, PATAH, QAMATS, HOLAM, DAGESH, SHEWA = (chr(x) for x in (0x5B4, 0x5B5, 0x5B6, 0x5B7, 0x5B8, 0x5B9, 0x5BC, 0x5B0))
FULL = {HIRIQ, TSERE, SEGOL, PATAH, QAMATS, HOLAM, '\u05BA', '\u05BB', '\u05C7'}
REDUCED = {SHEWA, '\u05B1', '\u05B2', '\u05B3'}
GUTTURAL = 'אהחער'
# Marks with a fixed place, whatever the stress. PASHTA is Joseph's Qadma.
AT_END = {'PASHTA', 'TELISHA_QETANA', 'SEGOL', 'ZARQA'}
AT_START = {'TELISHA_GEDOLA', 'YETIV'}
EITHER = {'QADMA_AZLA'}                 # not told apart on the site: pashta at the end, or qadma on the stress
LOOSE = {'MERKHA', 'METEG', 'SILLUQ'}   # the same stroke. A meteg marks a second, lighter stress, and can stand beside a shewa
NOT_CHECKED = {'NONE', 'UNCLEAR', 'CROP', 'OTHER'}

Stress = namedtuple('Stress', 'letters sure why')     # letters: likeliest first. sure: only one is expected
Flag = namedtuple('Flag', 'level letter why')         # letter: the letter to look at instead, or None


def parse(word):
    """[(letter, {points})] for the Hebrew letters of the word"""
    out = []
    for ch in unicodedata.normalize('NFD', word):
        if 'א' <= ch <= 'ת':
            out.append((ch, set()))
        elif out and 0x5B0 <= ord(ch) <= 0x5C7 and ch != '\u05BD':
            out[-1][1].add(ch)
    return out


def syllables(word):
    """For each syllable with a full vowel, the letter that opens it. A letter with only a shewa leans on the next syllable."""
    w = parse(word) if isinstance(word, str) else word
    out = []
    for k, (c, p) in enumerate(w):
        v = p & FULL
        bare = k > 0 and not w[k - 1][1] & (FULL | REDUCED)          # the letter before has no vowel of its own
        if c == 'ו' and bare and (HOLAM in v or (DAGESH in p and not v and SHEWA not in p)):
            out.append(k - 1)                                        # וֹ and וּ are the vowel of the letter before
        elif c == 'ו' and k == 0 and DAGESH in p and not v:
            out.append(0)                                            # "and", read u-
        elif v and not (k == len(w) - 1 and c in 'חעה' and v == {PATAH} and out):   # not the pataḥ slipped in before a final guttural
            out.append(k)
    return out


def stress(word):
    """Where the main stress is expected. It is on the last syllable unless the ending says otherwise."""
    w = parse(word) if isinstance(word, str) else word
    s = syllables(w)
    if w and w[0][0] == 'ו' and DAGESH in w[0][1] and not w[0][1] & FULL and len(s) > 1:
        s = s[1:]                                                    # u- ("and") is never stressed
    if not s:
        return Stress([], False, 'no vowels to go by')
    if len(s) == 1:
        return Stress(s, True, 'one syllable')
    last, pen = s[-1], s[-2]
    both = lambda first, why: Stress([first, pen if first == last else last], False, why)
    t = ''.join(c for c, _ in w)
    tail = lambda n: w[-n][1]                                        # the points of the nth letter from the end
    vowel = lambda n: tail(n) & FULL
    # endings that are always unstressed
    if t.endswith('והי') and HIRIQ in tail(2):
        return Stress([pen], True, '-hi ("his") is not stressed')
    if t.endswith('והא') or t.endswith('הא') and not t.endswith('אלהא') and QAMATS in tail(2) and QAMATS in w[pen][1]:
        return Stress([pen], True, '-aha and -uha ("her") are not stressed')
    if t.endswith('יכי') and HIRIQ in tail(2):
        return Stress([pen], True, '-ekhi ("your", to a woman) is not stressed')
    if t.endswith('ני') and HIRIQ in tail(2) and (pen == len(w) - 3 and PATAH in tail(3) or t.endswith('וני')):
        return Stress([pen], True, '-ani and -uni ("me") are not stressed')
    if t[-2:-1] == 'י' and HIRIQ in tail(2) and vowel(3) & {PATAH, QAMATS}:
        return Stress([pen], True, '-ayin, and nouns like ḥayil, are stressed on the a')
    if last == len(w) - 2 and SEGOL in tail(2) and DAGESH not in tail(2) and vowel(3) & {SEGOL, TSERE, HOLAM} and pen == len(w) - 3:
        return Stress([pen], True, 'a noun like melekh')
    if re.sub('^[ובדכלמ]+(?=כלא|עלא)', '', t) in ('כלא', 'עלא') and vowel(3) & {HOLAM, TSERE}:
        return both(pen, 'kolla ("all") and ʻella ("above") are stressed on the first syllable')
    # endings that two kinds of word share
    if t.endswith('הי') and HIRIQ in tail(2):
        return both(pen, '-hi: "him" is not stressed, but "my" is, as in elahi')
    if t.endswith('יתי') and HIRIQ in tail(2):
        return both(pen, '-eti: "I" is not stressed, but "my" is, as in beti')
    if t.endswith('ת') and QAMATS in tail(1):
        return both(pen, '-ta: "you" is not stressed')
    if t.endswith('ו') and DAGESH in tail(1):
        return both(pen, '-u: "they" in a verb is not stressed, but a noun like malkhu is stressed at the end')
    if t.endswith('נא') and QAMATS in tail(2):
        return both(last, '-na: "we" or "our" is not stressed, but a noun ending in -na is stressed at the end')
    if t.endswith('תא') and QAMATS in tail(2) and SHEWA in tail(3):
        return both(last, '-ta: "you" in a verb is not stressed, but a noun ending in -ta is stressed at the end')
    if t.endswith('ית') and vowel(3) & {HIRIQ, TSERE}:
        return both(pen, '-it: "I" in a verb can be stressed on the syllable before')
    if t.endswith('י') and HIRIQ in tail(2):
        return both(last, '-i: a command to a woman is not stressed on it, but "my" is')
    if t.endswith('ת') and last == len(w) - 2 and tail(2) & {PATAH, SEGOL}:
        return both(pen, '-at: "she" in a verb can be stressed on the syllable before, but "the ... of" is stressed at the end')
    if last == len(w) - 2 and PATAH in tail(2) and DAGESH not in tail(2) and (t[-1] in GUTTURAL or t[-2] in GUTTURAL):
        return both(last, 'a guttural near the end: may be a noun like taʻam, stressed on the syllable before')
    return Stress([last], True, 'the last syllable')


def check(word, mark, letter):
    """None when the mark fits the letter, otherwise a Flag.

    'misplaced': no mark of this kind can belong to this letter. Nearly always the ink has drifted, or the scribe's spelling differs.
    'unusual':   the letter opens a syllable, but not the one expected to be stressed. Rarer, and sometimes simply right.
    """
    w = parse(word)
    s = syllables(w)
    if mark in NOT_CHECKED or not s or not 0 <= letter < len(w) or ''.join(c for c, _ in w).endswith('יי'):
        return None                                                  # no vowels, or the divine name, whose points aren't its own
    end = len(w) - 1
    if mark in AT_END or mark in AT_START:
        place = end if mark in AT_END else 0
        if letter == place or letter in s:                           # some are written a second time, on the stress
            return None
        return Flag('misplaced', place, f'this mark is written on the {"last" if place else "first"} letter')
    if mark in EITHER and letter == end:
        return None
    st = stress(w)
    if letter in s:
        if letter in st.letters or mark in LOOSE:
            return None
        return Flag('unusual', st.letters[0], st.why)
    before = [k for k in s if k < letter]
    if mark in LOOSE and w[letter][1] & REDUCED:
        return Flag('unusual', before[-1] if before else s[0], 'a meteg can stand beside a shewa, a maʼarikh cannot')
    # ink drifts to the left, so the syllable just to the right is the first place to look
    return Flag('misplaced', before[-1] if before else s[0], 'this letter has no full vowel of its own, so it does not open a syllable')
