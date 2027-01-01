"""python3 -m unittest test_rules.py   (needs no other file)"""
import unittest
from check import flag, respell
from rules import check, parse, stress, syllables


class Rules(unittest.TestCase):
    def test_elliots_examples(self):
        f = check('עֶדְרִין', 'MAHAPAKH', 3)                          # Genesis 29:2: the ink is under the yod
        self.assertEqual((f.level, f.letter), ('misplaced', 2))       # it belongs to the resh
        self.assertIsNone(check('עֶדְרִין', 'MAHAPAKH', 2))
        for letter in (4, 2):                                         # Genesis 28:13: a qadma at the end, for a stress on the third letter
            self.assertIsNone(check('אֱלָהֵיהּ', 'QADMA_AZLA', letter))
        self.assertEqual(check('אֱלָהֵיהּ', 'MUNAH', 4).letter, 2)     # other marks are not written at the end

    def test_syllables(self):
        for word, want in [('עֶדְרִין', [0, 2]), ('תְּלָתָא', [1, 2]), ('עֲלוֹהִי', [1, 3]), ('מַלְכוּתָא', [0, 2, 4]), ('וּבָתַר', [0, 1, 2]), ('רוּחַ', [0]), ('נֹחַ', [0]), ('קְצוֹ', [1]), ('עָוֹן', [0, 1])]:
            self.assertEqual(syllables(word), want, word)

    def test_stress(self):
        for word, want in [('מַלְכָּא', 2), ('עֲלוֹהִי', 1), ('אֲבוּהִי', 1), ('עֵינָהָא', 2), ('אֱלָהָא', 2), ('אֱדַיִן', 1), ('חַיִל', 0), ('מֶלֶךְ', 0), ('שַׁלְּחַנִי', 2), ('חֲזֵיתִי', 1), ('וּמַן', 1)]:
            self.assertEqual(stress(word).letters[0], want, word)
        for word in ('עֲבָדוּ', 'מַלְכוּ', 'לָנָא', 'עִדָּנָא', 'עֲבָדִית', 'נְפָלַת', 'אֱלָהִי', 'אוֹרַח'):     # two kinds of word end like this
            s = stress(word); self.assertEqual((s.sure, sorted(s.letters)), (False, syllables(word)[-2:]), word)

    def test_flags(self):
        self.assertEqual(check('מַלְכָּא', 'TIPEHA', 0).level, 'unusual')
        self.assertIsNone(check('מַלְכָּא', 'METEG', 0))                # a meteg marks a second stress
        self.assertEqual(check('מַלְכָּא', 'TIPEHA', 3).letter, 2)
        self.assertIsNone(check('מַלְכָּא', 'PASHTA', 3)); self.assertEqual(check('מַלְכָּא', 'PASHTA', 1).letter, 3)
        self.assertIsNone(check('מַלְכָּא', 'YETIV', 0)); self.assertEqual(check('מַלְכָּא', 'YETIV', 3).letter, 0)
        for word, mark in (('יְיָ', 'TIPEHA'), ('מלכא', 'TIPEHA'), ('מַלְכָּא', 'NONE'), ('מַלְכָּא', 'OTHER')):           # nothing to go by
            self.assertIsNone(check(word, mark, 0))

    def test_two_pointings(self):
        self.assertIsNone(flag(['מַלְכָּא', 'מֶלְכָא'], 'TIPEHA', 2)); self.assertIsNone(flag([], 'TIPEHA', 3))

    def test_respell(self):
        plain = lambda x: [(c, sorted(p)) for c, p in parse(x)]
        self.assertEqual(plain(respell('אֱלָהֵהּ', 'אלהיה')), plain('אֱלָהֵיהּ'))
        self.assertEqual(syllables(respell('יַעֲקוֹב', 'יעקב')), [0, 2])
        self.assertIsNone(respell('מַלְכָּא', 'מלכתא')); self.assertIsNone(respell('בַּיִת', 'בת'))


if __name__ == '__main__':
    unittest.main()
