# Which letter a mark belongs to

A guide to how Targum Aramaic decides where a mark goes, and a check built on it. Use it whenever a mark's ink and the grammar seem to disagree.

It began with Elliot's rule (December 31, 2026): *the accent is on the first letter of its syllable. A mark is often written slightly after that letter, and can look closer to the next one, but it still belongs to the letter before.*

## The rules

**1. A mark belongs to the letter that opens a syllable with a full vowel.** This is Elliot's rule, and it has almost no exceptions:

| Text | Marks that show the stress | On such a letter |
| --- | --- | --- |
| Aramaic of Daniel and Ezra (Leningrad text) | 3,511 | all 3,511 |
| Hebrew Tora (Leningrad text) | 56,863 | all but 2 |
| Targum in Vat.ebr.448, 56 pages, read by the picture model | 2,176 | 2,159 (99.2%) |

So these can't carry a stress mark:

- a silent yod, vav, he or alef: the yod of מַלְכִין, the vav of עֲלוֹהִי
- a letter that only closes a syllable: the nun of מַלְכִין
- a letter with only a shewa or ḥaṭaf: the tav of תְּלָתָא. The stress is on the lamed or the second tav.
- "and" when it is read u-: וּמַן

**2. Ink drifts to the left.** The vowel is written under the letter, and the mark goes to its left. On a narrow letter that puts the mark under the next one. Measured on 159 marks in the Hebrew of Vat.ebr.448, where the right letter is known:

- 82% sit left of the middle of their own letter.
- 23% are closer to the middle of the *next* letter. With a ḥiriq under the letter it is 30% (of 53).

So when a mark seems to be on a letter that can't carry it, look at the letter to its **right** first.

**3. The same goes for vowels.** A ḥiriq beside a yod nearly always belongs to the letter before: 13,793 times in the printed Onqelos, against 1,203 where the yod itself has it (as in אֱדַיִן).

**4. Some marks have a fixed place, whatever the stress.** For these, the edge of the word *is* the right letter.

| Written on | Marks (code) |
| --- | --- |
| Last letter | Qadma of the pashṭa kind (`PASHTA`), Talsa Up (`TELISHA_QETANA`), Segolta (`SEGOL`), Zarqa (`ZARQA`) |
| First letter | Talsa Down (`TELISHA_GEDOLA`), Yetiḇ (`YETIV`) |

- An example is מַלְכִין֙ in Ezra 4:15 (Leningrad text): the mark is at the very end, on the fifth letter, while the stressed syllable opens on the third.
- On 56 pages of Targum, the picture model found 248 of 251 marks of the pashṭa kind on the last letter.
- The other qadma (code `QADMA`) looks the same but stands on the stressed letter. The place is the way to tell them apart.
- A pashṭa can be written twice, once on the stress and once at the end.

**5. A meteg is a lighter, second stress.** It can come earlier in the word, and can stand beside a shewa. The model doesn't tell it from merkha, so that stroke is judged loosely.

## Where the stress falls

On the last syllable, unless the ending says otherwise.

| Ending | Stress | Example |
| --- | --- | --- |
| most words, and "the" (-a) | last | מַלְכָּ֖א |
| -ohi, -uhi ("his") | before the last | עֲל֖וֹהִי |
| -aha, -uha ("her") | before the last | עֵינָ֖הָא |
| -ani, -uni ("me"), -ekhi ("your", to a woman) | before the last | שַׁלְּחַ֖נִי |
| -ayin, and nouns like ḥayil | on the a | אֱדַ֖יִן |
| nouns like melekh | before the last | מֶ֖לֶךְ |
| kolla ("all"), ʻella ("above") | either seen | כֹּ֖לָּא |
| -u | "they" in a verb: before the last. A noun like malkhu: last | עֲבַ֖דוּ |
| -na | "we", "our": before the last. A noun such as ʻiddana: last | לַ֖נָא |
| -ta | "you": before the last. A noun: last | |
| -it, -eti | "I": can be before the last. "My": last | |
| -at | "she" in a verb: can be before the last. "The ... of": last | |
| a guttural near the end | may be a noun like taʻam, stressed before the last | אַ֖רַע |

Where an ending is shared by two kinds of word, the check accepts both places. It does not guess.

- **How often it holds.** Daniel and Ezra: 2,799 of 2,843 words of two or more syllables. Most of the rest are names (Dareyavesh, Koresh) or rare words.
- **On new pages.** The rules were set with 38 pages of Vat.ebr.448 in view and then tried on 18 others. Of 724 marks the model read clearly, 712 fitted (98.3%). Three endings were added after that, so 98.3% is the fair figure.
- **Onqelos is not Daniel.** Winer's grammar says verb endings that are stressed before the last in Daniel and Ezra are sometimes stressed on the last in Onqelos.
- **The stress can move back** before a word that begins with a stressed syllable.

## When the ink and the grammar disagree

`check.py` lists the word for a person. It never changes a reading or an answer. What to look at, in order:

1. **Drift.** Does the letter to the right fit?
2. **A fixed place.** Is it one of the marks in rule 4?
3. **The scribe's own vowels.** The check uses *printed* vowels, and the scribe's can differ. The print has אֲרַע where the mark in the manuscript fits אַרַע.
4. **The scribe's spelling**, or a word cut in the wrong place.
5. **A real exception.** If it repeats, add it here.

A flag is `misplaced` (the letter can't carry this mark) or `unusual` (it can, but the stress isn't expected there). The divine name is never flagged, because its points aren't its own.

## How this meets the model and the site

- **The model already learns the drift.** It trains on Hebrew letters labelled with the letter a mark *belongs to*, so a drifted mark is part of what it sees. It does not know syllables.
- **The Hebrew hint** uses the stressed syllable in the same way, but only for unclear pictures.
- **A reviewer's letter should mean the same thing as the model's:** the letter the mark belongs to. That is the kaf in מלכין, not the yod, and the last letter for a pashṭa.
- **The main score does not use the letter.** Which letter is reported on a line of its own. If some people answer by the nearest ink and others by the letter it belongs to, that line looks worse than it is.
- **Saved answers stay as they are.**

## Run it

Needs only Python 3. The Onqelos text is described in the [main README](../../README.md).

```bash
python3 -m unittest test_rules.py
python3 prove.py package/wlc                # the Daniel, Ezra and Tora figures, from the npm package morphhb 2.0.2
python3 check.py --onqelos /tmp/taam/txt --readings hint448.json hint19.json --list flagged.json
python3 check.py --onqelos /tmp/taam/txt --answers review.json
```

- It finds the printed vowels for 2,052 of the 2,130 review words.
- It has not been run on the real readings or answers yet.
- Only totals are printed. `flagged.json` holds what the model read, so keep it from anyone still reviewing, and never commit it.

## How sure this is

- The Daniel, Ezra and Tora figures come from a checked text, and `prove.py` repeats them.
- The Vat.ebr.448 figures come from the model's clear readings (at least 80% sure), **not from an expert**. They use 56 pages spread over the book, none of them review pages (60-75).
- The drift was measured by computer on marks the model already read correctly, away from crowded letters, so the true share is probably higher.

Sources: [Winer, *A Grammar of the Chaldee Language*, section 3](https://archive.org/download/grammarofchaldee00wine/grammarofchaldee00wine.pdf) for the stress. [Kirk, *On the Hebrew mark METEG* (2004)](https://www.unicode.org/L2/L2004/04194-kirk-meteg.pdf) for a mark moving left of a vowel.
