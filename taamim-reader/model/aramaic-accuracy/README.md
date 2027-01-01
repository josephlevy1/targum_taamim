# How well the model reads the Aramaic

`score.py` compares the model's readings with the reviewers' answers from taam.im, and shows how often reviewers agree with each other. It needs only Python 3, with nothing to install.

**It has only been run on made-up answers so far.** There is no real Aramaic figure yet.

## Try it without any private file

```bash
cd taamim-reader/model/aramaic-accuracy
python3 demo.py                            # a full report on made-up answers and readings
python3 -m unittest test_score.py          # the tests
```

## Run it on the real answers

1. **Answers.** Any one of these works, and they all give the same report:
   - open the private view-only link with `api/review` added to the end, and save the page as `review.json`
   - "Download every answer" on Joseph's results page (`answers.jsonl`)
   - a copy made by `review-site/mini/backup.mjs`
2. **Readings.** `key.json`, `hint448.json` and `hint19.json`, any of them. Ask Joseph, and only if you are not reviewing words yourself. Without them, the report still shows how the reviewers agree.

```bash
python3 score.py --answers review.json --readings hint448.json hint19.json key.json
```

Never commit these files. Git ignores them under the names used here. The report holds totals only: no names (unless you add `--names`), no word ids, and never what the model read on a given word.

## What it counts

- **Right:** the reading has the same marks as the most common answer on that word. Tied words have no most common answer, so they are listed apart. "Same as model" uses every answer, ties included.
- **Likely range:** where the true share probably lies (95%), given how many words have been answered.
- **Reviewers with each other:** on words that two or more people answered, how often all agree, how often two of them agree, and Krippendorff's alpha ("Beyond chance"), which allows for lucky agreement.
- **The model beside a person:** on the same words, how often two people agree and how often the model agrees with a person. If these are close, the model is about as consistent as a reviewer.
- **Words with a maqqaf:** how many "no mark" answers are on a word joined to the next one, which needs no mark of its own, and how many are not, where the scribe may have left the mark out. This changes none of the other figures. It shows only once someone has noted a maqqaf.
- **The Hebrew hint:** how many words it put right and how many it spoiled, with the picture-only reading always shown beside it.

## Rules it follows

- **No answer is dropped.** The first table accounts for every one. "Unclear" and "wrong word shown" can't be right or wrong, so they are counted there and not compared. Answers with `*`, given after opening the results, are compared on a line of their own.
- `MERKHA`, `MERKHA_ONLY` and `METEG` are one mark. So are `PASHTA`, `QADMA` and `QADMA_AZLA`.
- `SHALSHELET`, `MERKHA_KEFULA` and `QARNEY_PARA` count as `OTHER`: they had no button at first, and the model has no class for them.
- If a set of readings never names Segolta, Zarqa, Shene gerishin, Talsa (Down), Yetiḇ or Pazer gadol, it comes from an early model that could only say "another mark" for them, and that counts as right.
- Which letter a mark is on is reported apart, and is not part of "Right".

## Careful when comparing with other figures

- The Hebrew 94.6% also left out the letter, but it told qadma from azla and skipped words with rare marks. The two are only roughly comparable.
- The model never saw the Vat.ebr.448 review pages. It did train on the **Hebrew** of all the Vat.ebr.19 review pages, including the 15 test pages (`../vatican-19/pages.json`), though never on their Aramaic. So Vat.ebr.448 is the cleaner test.
