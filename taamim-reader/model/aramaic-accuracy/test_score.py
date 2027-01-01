"""python3 -m unittest test_score.py   (made-up answers only)"""
import io, json, tempfile, unittest
from contextlib import redirect_stdout
from pathlib import Path
import demo, score
from score import Answer, Reading, Source, accuracy, agreement

WORDS = [dict(id='w001', t='אבג'), dict(id='w201', t='אבג'), dict(id='w1001', o='v19-0001', b='19', t='אבג', s=1)]


def answers(*rows):
    return [Answer(*r) for r in rows]


class Marks(unittest.TestCase):
    def same(self, a, b):
        return Answer(0, 'w001', a).marks == Answer(1, 'w001', b).marks

    def test_merged_marks(self):
        for a, b in [('MERKHA', 'METEG'), ('MERKHA_ONLY', 'METEG'), ('PASHTA', 'QADMA'), ('QADMA', 'QADMA_AZLA'), ('OTHER', 'SHALSHELET'), ('TIPEHA+MUNAH', 'MUNAH+TIPEHA')]:
            self.assertTrue(self.same(a, b), (a, b))
        for a, b in [('MERKHA', 'TIPEHA'), ('NONE', 'MERKHA'), ('GERESH', 'GERSHAYIM'), ('MUNAH', 'MUNAH+TIPEHA'), ('OTHER', 'PAZER')]:
            self.assertFalse(self.same(a, b), (a, b))

    def test_unclear_and_seen_are_not_scored(self):
        self.assertEqual([a.scored for a in answers((0, 'w001', 'UNCLEAR'), (0, 'w001', 'CROP'), (0, 'w001', 'NONE*'), (0, 'w001', 'NONE'))], [False, False, False, True])

    def test_letters(self):
        self.assertEqual(Answer(0, 'w001', 'METEG+TIPEHA', '0+2').placed, {(0, 'MERKHA'), (2, 'TIPEHA')})
        for letters in (None, '', '-', '?', '0+?', '0'):
            self.assertIsNone(Answer(0, 'w001', 'METEG+TIPEHA', letters).placed)

    def test_rare_marks(self):
        old = Source({'w001': Reading(['OTHER'])}); new = Source({'w001': Reading(['OTHER']), 'w002': Reading(['SEGOL'])})
        self.assertTrue(old.matches('w001', frozenset({'SEGOL'})))      # the first models could not name it
        self.assertFalse(new.matches('w001', frozenset({'SEGOL'})))     # this one can, so OTHER is a miss
        self.assertFalse(old.matches('w001', frozenset({'TIPEHA'})))

    def test_every_site_button_has_a_name(self):
        code = (score.WORDS.parents[1] / 'src/worker.js').read_text(encoding='utf-8').split("MARKS='")[1].split("'")[0].split()
        self.assertEqual([m for m in code if score.merged(m) not in score.NAMES], [])


class Counting(unittest.TestCase):
    def test_accuracy(self):
        src = Source({'w001': Reading(['TIPEHA']), 'w201': Reading(['MUNAH'])})
        s = accuracy(answers((0, 'w001', 'TIPEHA'), (1, 'w001', 'TIPEHA'), (2, 'w001', 'NONE'), (0, 'w201', 'MUNAH'), (1, 'w201', 'NONE'), (0, 'w1001', 'NONE'), (3, 'w001', 'UNCLEAR')), src)
        self.assertEqual(s, dict(words=1, right=1, tied=1, answers=5, same=3, unread=1))

    def test_agreement(self):
        a = agreement(answers((0, 'w001', 'TIPEHA', '1'), (1, 'w001', 'TIPEHA', '2'), (2, 'w001', 'NONE'), (0, 'w201', 'PASHTA'), (1, 'w201', 'QADMA'), (0, 'w1001', 'NONE')))
        self.assertEqual((a['words'], a['all_same'], a['placed'], a['same_place']), (2, 1, 1, 0))
        self.assertAlmostEqual(a['pairs'], (1 / 3 + 1) / 2)

    def test_alpha(self):
        # Krippendorff's published nominal example: 4 observers, 12 units, alpha 0.743
        grid = ['1 2 3 3 2 1 4 1 2 . . .', '1 2 3 3 2 2 4 1 2 5 . 3', '. 3 3 3 2 3 4 2 2 5 1 .', '1 2 3 3 2 4 4 1 2 5 1 .']
        rows = [Answer(p, f'u{i}', 'M' + v) for p, l in enumerate(grid) for i, v in enumerate(l.split()) if v != '.']
        self.assertAlmostEqual(agreement(rows)['alpha'], .743, 3)
        self.assertEqual(agreement(answers((0, 'a', 'NONE'), (1, 'a', 'NONE')))['alpha'], None)

    def test_maqqaf(self):
        a = answers((0, 'w001', 'NONE', None, True), (1, 'w001', 'NONE'), (0, 'w201', 'MUNAH', '0', 1), (1, 'w201', 'UNCLEAR', None, 1), (2, 'w201', 'NONE*', None, 1), (0, 'w1001', 'NONE'))
        src = Source({'w001': Reading([]), 'w201': Reading(['MUNAH']), 'w1001': Reading(['TIPEHA'])})
        self.assertEqual(score.maqqaf(a, src), dict(answers=4, words=2, none=1, marked=1, other=2, none_alone=2, none_model=(1, 1), none_alone_model=(1, 2)))
        plain = [Answer(x.who, x.word, x.value) for x in a]           # a maqqaf changes none of the other figures
        self.assertEqual(accuracy(a, src), accuracy(plain, src)); self.assertEqual(agreement(a)['pairs'], agreement(plain)['pairs'])

    def test_wilson(self):
        lo, hi = score.wilson(90, 100); self.assertAlmostEqual(lo, .826, 3); self.assertAlmostEqual(hi, .945, 3)
        self.assertEqual(round(score.wilson(5, 5)[1], 6), 1)


class Files(unittest.TestCase):
    def setUp(self):
        t = tempfile.TemporaryDirectory(); self.addCleanup(t.cleanup); self.dir = Path(t.name)

    def write(self, name, x):
        p = self.dir / name; p.write_text(x if isinstance(x, str) else json.dumps(x), encoding='utf-8'); return p

    def test_the_three_downloads_give_the_same_answers(self):
        rows = [('a', 'w001', 'TIPEHA', '1'), ('a', 'w201', 'NONE', None), ('b', 'w001', 'PASHTA+METEG*', '0+?')]; T = '2027-01-01'
        review = dict(reviewers=[dict(name='A'), dict(name='B')], notes=[[0, 'w201', 0, '', T, 1], [1, 'w001', 1, 'x', T, 0], [1, 'w201', 1, '', T]], answers=[['ab'.index(r), w, v, l, T] for r, w, v, l in rows])
        lines = ''.join(json.dumps(dict(reviewer=r, word=w, value=v, letters=l, at=T, name=r.upper(), maqaf=int((r, w) == ('a', 'w201')))) + '\n' for r, w, v, l in rows)
        copy = dict(format='marks-check-copy-1', counts=dict(reviewers=2, answers=3), reviewers=[dict(id=i, name=i.upper(), answers=json.dumps([[w, v, T, l] for r, w, v, l in rows if r == i]), notes=json.dumps([['w201', 0, '', T, 1]] if i == 'a' else [['w001', 1, 'x', T]])) for i in 'ab'])
        got = []
        for n, d in (('r.json', review), ('a.jsonl', lines), ('c.json', copy)):
            a, names = score.load_answers(self.write(n, d)); got.append([(names[x.who], x.word, x.value, x.marks, x.placed, x.maqaf) for x in a])
        self.assertEqual(got[0], got[1]); self.assertEqual(got[0], got[2]); self.assertEqual(len(got[0]), 3); self.assertEqual([g[-1] for g in got[0]], [False, True, False])
        self.assertEqual(len(score.load_answers(self.write('one.jsonl', lines.splitlines()[0]))[0]), 1)
        for bad in (lines + lines, dict(copy, counts=dict(reviewers=2, answers=4)), dict(x=1)):
            with self.assertRaises(ValueError):
                score.load_answers(self.write('bad', bad))

    def test_readings(self):
        h = lambda i: dict(id=i, picture=[dict(letter=1, mark='PASHTA')], with_hint=[], sureness=.5)
        f = [self.write('448', [h('w001')]), self.write('19', [h('v19-0001')]), self.write('key', [dict(id='w001', model=['SILLUQ'], siteraw=[])])]
        s = score.load_readings(f, WORDS)
        self.assertEqual(list(s), [score.PICTURE, score.HINT, score.KEY, score.SITE]); self.assertEqual(set(s[score.PICTURE].by), {'w001', 'w1001'})
        self.assertEqual(s[score.PICTURE].by['w001'].placed, {(1, 'QADMA_AZLA')}); self.assertEqual(s[score.KEY].by['w001'].marks, {'MERKHA'})
        for bad in ([f[0], f[0]], [self.write('x', [h('w999')])]):
            with self.assertRaises(ValueError):
                score.load_readings(bad, WORDS)

    def run_report(self, *args):
        with redirect_stdout(io.StringIO()) as o:
            score.main([str(a) for a in args])
        return o.getvalue()

    def test_report_recovers_known_error_rates_and_stays_private(self):
        f = demo.make(self.dir, model=.9, person=1); text = self.run_report('--answers', f['review'], '--readings', f['hint448'], f['hint19'], f['key'])
        part = text.split('PICTURE ONLY')[1].split('All words')[1].split(); self.assertAlmostEqual(float(part[1].rstrip('%')), 90, delta=3)
        self.assertEqual(text.split('REVIEWERS WITH')[1].split('All words')[1].split()[1:4], ['100.0%', '100.0%', '1.00'])
        self.assertNotIn('Made-up', text); self.assertNotRegex(text, r'\bw\d{3,4}\b'); self.assertNotIn('v19-', text)
        self.assertIn('Made-up 1', self.run_report('--answers', f['review'], '--names'))

    def test_every_answer_is_in_the_first_table(self):
        odd = [[0, 'w001', 'NEWMARK', None, ''], [0, 'w9999', 'TIPEHA', '0', ''], [0, 'w201', 'UNCLEAR*', None, ''], [0, 'w202', 'CROP', None, ''], [0, 'w203', 'UNCLEAR', None, '']]
        text = self.run_report('--answers', self.write('r', dict(reviewers=[dict(name='A')], answers=odd, notes=[])))
        head = text.split('REVIEWERS WITH')[0].splitlines(); self.assertIn('ANSWERS: 5 from 1', head[0])
        self.assertEqual([int(l.split()[-1]) for l in head[2:6]], [2, 1, 1, 1]); self.assertIn('NEWMARK', text); self.assertIn('not in the word list', text)

    def test_maqqaf_in_the_report(self):
        d = dict(reviewers=[dict(name='A')], answers=[[0, 'w001', 'NONE', None, ''], [0, 'w201', 'NONE', None, '']], notes=[[0, 'w001', 0, '', '', 1]])
        text = self.run_report('--answers', self.write('r', d)); self.assertIn('Seen in 1 answers, on 1 words: 1 with "no mark"', text); self.assertRegex(text, r'no maqqaf noted +1\b')
        self.assertNotIn('MAQQAF', self.run_report('--answers', self.write('r', dict(d, notes=[]))))

    def test_no_answers_yet(self):
        f = demo.make(self.dir); text = self.run_report('--answers', self.write('r', dict(reviewers=[], answers=[], notes=[])), '--readings', f['key'])
        self.assertIn('ANSWERS: 0', text)


if __name__ == '__main__':
    unittest.main()
