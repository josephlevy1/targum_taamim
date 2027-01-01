# Reading ṭeʻamim from manuscripts

**Start here.** This folder holds the new part of Taam.im: a site where people mark the ṭeʻamim they see on Aramaic words, and a model that learns to read them from manuscript photos. The rest of the repo is the original editor.

## The goal

Targum Onqelos (the Aramaic Tora translation) was sung with ṭeʻamim, but few manuscripts write them and no complete, checked text of them is available in the project. Taam.im began as an editor that *guesses* the Aramaic marks by copying them over from the Hebrew verse. The new direction is to *read* the marks from old manuscripts that contain them, with people who know ṭeʻamim checking the results. Joseph owns the project and makes its decisions.

## Where things stand (evening of December 31, 2026)

| Part | Status |
| --- | --- |
| Review site at [taam.im](https://taam.im) | Live. People mark what they see on Aramaic words, and can flag a possible manuscript error or leave a comment. It is still being changed. |
| Model that reads marks | Works on Hebrew: the best run reads 94.6% of words exactly right on unseen pages. |
| Accuracy on **Aramaic** | **Not measured yet.** The script is ready (`model/aramaic-accuracy/`), and needs the reviewers' answers. Don't quote the Hebrew figure for Aramaic. |
| Original Taam.im editor (`apps/`, `packages/`) | Switched off at taam.im for now, to be brought back later. Nothing was deleted. |
| Model readings going into the editor | Not built. |

## How the reading works

General text recognition (OCR) ignores ṭeʻamim, so this is a pipeline of small steps:

1. **Find the lines.** Clean the page photo, find the text columns, straighten them and find each line.
2. **Find the place in the Tora.** Tesseract reads the Hebrew letters roughly. That rough text is matched against the known Hebrew and Onqelos text, so each line gets its exact verse and letters.
3. **Cut the line into letters.** A small letter network and typical letter widths decide where each known letter sits.
4. **Label for free.** In the *Hebrew* verses, the marks are already known from the Westminster Leningrad Codex text. Each cut letter gets that mark as its label, so nobody labels by hand.
5. **Train a small image classifier.** It sees a 68 by 70 pixel window around one letter and picks one of 22 classes: no mark, a mark, or "other". Halfway through, it drops labels it firmly contradicts, since the scribe may differ from the printed text.
6. **Read the Aramaic** in the same manuscript, by the same scribe, with the same classifier.

The main source is **Vat.ebr.448** (Vatican Library): each Hebrew verse is followed by its Targum, by one scribe, with marks on both. **Vat.ebr.19** is the second source.

### Manuscripts listed as further references

These are in the source list (`apps/web/lib/book-sources.ts`), but the model hasn't read them yet. Checked on December 31, 2026:

| Manuscript | What it holds | Marks on the Targum | Photos |
| --- | --- | --- | --- |
| [Vat.ebr.14](https://digi.vatlib.it/view/MSS_Vat.ebr.14) | The Torah, each verse followed by Onqelos, in three columns. France, 1239. | Yes: in the Vatican catalogue, and seen on folio 14r | Vatican Library, same terms as Vat.ebr.448 |
| [Rösel Bible](https://www.masoretica.org/?book=Genesis&chapter=1&layer=targum&manuscript=roesel&targum=onkelos&verse=1), Berlin Ms. or. fol. 1 (Torah volume) | The Torah, each verse followed by Onqelos, in three columns. Ashkenaz, 14th century, with the pointing finished in 1455. | Yes: seen on folio 29r | Berlin State Library, listed by Masoretica as public domain |
| [Paris Hébreu 75](https://gallica.bnf.fr/ark:/12148/btv1b9002990f) | Onqelos and the Targum of the Prophets. The catalogue entry mentions no Hebrew text, and some leaves of Genesis are missing. | **Not confirmed.** Zotenberg's 1866 catalogue mentions vowel points but not ṭeʻamim. | Gallica, not opened yet |

In the first two, the marks on the Hebrew verses could label letters for free, as in step 4 above. Paris Hébreu 75 may have no Hebrew to do that with.

## Results so far

Share of Hebrew words with every mark exactly right, on 1,401 words from 16 pages the model never saw (Vat.ebr.448, images 60-75):

| Model | Trained on | Exact words |
| --- | --- | --- |
| First pilot | 16 pages of Vat.ebr.448, tested on held-out pages | 78.2% |
| Small network | 659 pages of Vat.ebr.448 | 93.3% |
| Small network | Vat.ebr.448 and Vat.ebr.19 | 93.0% |
| Pretrained ResNet-18 | Vat.ebr.448 | 92.9% |
| **Wider network** | Vat.ebr.448 and Vat.ebr.19 | **94.6%** |

- Each figure is a single run, so a gap of about one point can be chance.
- On the 70% of words the wider network is surest about, it is right 99.1% of the time.
- Weakest common mark: reḇiyaʻ, 84% found. Most others are at 94% or better.
- Merkha, meteg and silluq are one class for the model, because they are the same stroke.
- The wider network got 94.4% when trained on Vat.ebr.448 alone, and also with Leningrad Codex pages added. Those gaps are within chance, so more manuscripts haven't clearly helped yet. The bigger network did help.
- Averaging four wide models got 94.8%, also within chance of 94.6%. The simple choice is the single model, `mwide`.
- Lisbon 1491, a printed book, was the first test: 84% of Hebrew words. Its small Aramaic type matched poorly and was set aside.

## Decisions and rules

1. **Never remove or filter out a reviewer's answer**, even if it looks faulty.
2. **Keep the test pages out of training:** Vat.ebr.448 images 60-75, and the 15 Vat.ebr.19 images listed under `test_pages` in `taamim-reader/model/vatican-19/pages.json`.
3. **Don't train on the old site's Aramaic marks.** They are guesses copied from the Hebrew. Only Genesis 1:1 was ever verified there.
4. **Long training runs happen on Joseph's Mac mini**, not on paid cloud machines. Ask before anything that costs money.
5. **This repo is public. Never commit** manuscript photos, cropped letters, reviewers' names or answers, the private results link, keys, or the model's readings of the review words (`key.json`), because reviewers could see them.
6. The Vatican photos load from the Vatican Library's own server, with credit. The Leningrad Codex photos are for training only and must not be published.
7. Reviewers join by the plain link with just a name. No account.
8. Use Joseph's Sephardic names (below) for anything people read. Data and code keep the standard names.

## What we know about the marks

Joseph's experts:

- The mark follows the **Aramaic** stress, which often differs from the Hebrew.
- There is no known fixed rule for a Hebrew word that becomes several Aramaic ones. Look at what manuscripts do consistently.

A mark belongs to the letter that opens its syllable, but the ink often drifts left, towards the next letter. A few marks are always at the edge of the word instead. The rules and figures are in `model/aramaic-rules/`.

Counted in Vat.ebr.448 from the model's readings, **not checked by an expert**:

- Hebrew and Aramaic words that look alike carry the same mark in 95% of 1,682 clear pairs. In about 1 in 5 of those, it is on a different letter.
- מן קדם יי (38 places): מן never has a mark. In 19 it is joined as מן־קדם־יי, קדם has no mark, and יי takes the Hebrew mark. Otherwise קדם has its own mark, usually munaḥ.
- Where Hebrew ויאמר has mahapakh, ואמר has merkha before ליה or לה (9 of 9), and mahapakh before longer words (33 of 33).
- Where one Hebrew word becomes two, the second takes the Hebrew mark in 21 of 23 cases.

**The Hebrew hint is built, but not proven.** It is a step after the classifier that weighs its scores against what the Hebrew verse predicts, more strongly when the picture is unclear. A clear picture that disagrees is kept and flagged. Both readings are saved, so reviewers' answers can show whether it helps. Until then, don't call it more accurate, and don't tune it on the test words. See `taamim-reader/model/hebrew-hint/`.

## Names of the marks

**Careful:** Joseph's "Qadma" is the code's `PASHTA`, and "Azla" is the code's `QADMA`. On the site they are one button since 2026-12-31 17:56 ET, stored as `QADMA_AZLA`. Earlier answers keep the code they were stored with. When scoring, count `PASHTA`, `QADMA` and `QADMA_AZLA` as one mark. The model still tells the two apart.

| In code and data | Name to show people |
| --- | --- |
| `TIPEHA` | Ṭarḥa |
| `MERKHA` | Maʼarikh |
| `METEG` | Meteg or silluq |
| `MUNAH` | Shofar holekh |
| `ETNACHTA` | Atnaḥ |
| `ZAQEF_QATAN` | Zaqef qaṭon |
| **`PASHTA`** | **Qadma** |
| **`QADMA`** | **Azla** |
| **`QADMA_AZLA`** | **Qadma or azla** (one button on the site, not told apart) |
| `MAHAPAKH` | Shofar mehuppakh |
| `REVIA` | Raḇiyaʻ |
| `TEVIR` | Teḇir |
| `DARGA` | Darga |
| `GERESH` | Gerish |
| `GERSHAYIM` | Shene gerishin |
| `ZAQEF_GADOL` | Zaqef gadol |
| `YETIV` | Yetiḇ |
| `TELISHA_QETANA` | Talsa (Up) |
| `TELISHA_GEDOLA` | Talsa (Down) |
| `SEGOL` | Segolta |
| `ZARQA` | Zarqa |
| `PAZER` | Pazer gadol |
| `SHALSHELET` | Shalshelet |
| `MERKHA_KEFULA` | Tere ṭaʻme |
| `QARNEY_PARA` | Qarne phara |

In the review data, `MERKHA` means "merkha, meteg or silluq, not told apart", and `MERKHA_ONLY` is merkha itself.

## What's in the repo

| Folder | What it is |
| --- | --- |
| `taamim-reader/review-site/` | The review site at taam.im. Its README has the setup and the answer format. |
| `taamim-reader/model/vatican-448-whole/` | **Main model code:** the whole of Vat.ebr.448, with the small network's weights (`bm_small.pt`, 93.3%) |
| `taamim-reader/model/vatican-448-first-pages/` | The 16-page pilot. The main code imports files from here. |
| `taamim-reader/model/lisbon-1491/` | The first pilot. It holds the shared basics: matching text, cutting letters, the small network. |
| `taamim-reader/model/vatican-19/` | Finding Targum words in Vat.ebr.19 |
| `taamim-reader/model/targum-patterns/` | The counts of how Targum marks relate to the Hebrew ones |
| `taamim-reader/model/hebrew-hint/` | The step that uses the Hebrew verse to help with unclear Targum marks |
| `taamim-reader/model/aramaic-rules/` | **Which letter a mark belongs to:** the rules of Aramaic syllables and stress, and a check that lists words where the ink and the grammar disagree |
| `taamim-reader/model/aramaic-accuracy/` | The script that compares the model with reviewers' answers, and reviewers with each other |
| `taamim-reader/model/mac-mini/` | **Newest training runs**, with the best weights (`taam448/bm_mwide.pt`, 94.6%), all results, and the Leningrad Codex scripts. Weights trained on Leningrad photos are left out, because the rights to those photos aren't settled. |
| `apps/`, `packages/`, `config/` | The original Taam.im editor. See the repo's main `README.md`. |

## How to run each part

### Review site

Needs Node 22. Tested from a clean copy of the repo on December 31, 2026. It uses a throwaway local database.

```bash
cd taamim-reader/review-site
npm install
printf 'INVITE=local-invite-123\nADMIN=local-admin-12345\nBACKUP_KEY=local-backup-123\nVIEWER=local-viewer-123\n' > .dev.vars
npx wrangler d1 migrations apply marks-check --local
npx wrangler dev --port 8125
```

Open http://localhost:8125/ to review, and http://localhost:8125/a/local-admin-12345/ for the results page, and http://localhost:8125/v/local-viewer-123/ for the view-only page. The comparison with the model is missing there, because `key.json` is left out on purpose.

### Original editor

Needs Node 22 and pnpm 9.15.4.

```bash
pnpm install
pnpm typecheck
pnpm test
pnpm dev
```

It opens at http://localhost:3000. The database is not in Git, so it starts empty.

### Model

**This does not run from a clean copy yet.** These are working research scripts: folders are hard-coded (mostly under `/tmp/taam`), they import each other as if they were all in one folder, and some inputs are not in Git. Making it run cleanly is a good first task. What it needs:

- **Python 3** with numpy, opencv-python and torch, plus **Tesseract** with its Hebrew data.
- **All `.py` files in one working folder:** copy `lisbon-1491`, then `vatican-448-first-pages`, then `vatican-448-whole`, then the two `.pt` files and the `.json` and `.pkl` files.
- **Page photos**, saved as `/tmp/taam/vat/pg/<image number>.jpg` at full size. The [Vat.ebr.448 list of images](https://digi.vatlib.it/iiif/MSS_Vat.ebr.448/manifest.json) gives every address. They look like `https://digi.vatlib.it/iiifimage/MSS_Vat.ebr.448/Vat.ebr.448_0060_fa_0028v.jp2/full/full/0/default.jpg`, where 0060 is the image number. Download slowly, and don't commit them.
- **Hebrew text with marks:** the npm package `morphhb` 2.0.2, unpacked in `/tmp/taam/txt/mh/`.
- **Onqelos text:** Sefaria's public export, the Hebrew `merged.json` for each book under `https://storage.googleapis.com/sefaria-export/json/Tanakh/Targum/Onkelos/Torah/`, saved as `/tmp/taam/txt/onk_Genesis.json` and so on.
- **Old-site exports** for Genesis 20-41 (`ex_*.json`), used by the test step. That site is off, so ask Joseph for them.

Order: `fulltext.py` (joins the texts), `prep.py` (lines and rough letters), `pal.py` (place in the Tora), `cutp.py` (labelled letters), `btrain.py` (training), `bev.py` (scores). `prep.py`, `pal.py` and `cutp.py` take a page range such as `"range(10,711)"`. `mac-mini/taam448/` has newer versions of `btrain.py` and `bev.py`, which use the Mac's graphics chip. They need the letter crops and two test files, `eval.json` and `eval.npz`, which are only on the Mac mini. Training the small network takes about 10 minutes on an M1 Mac mini, and the wider one about 20.

## How to contribute

1. Work in this repo as an invited collaborator. No fork is needed.
2. Make a **new branch for each change**, starting from an up-to-date `main`. Never push to `main`.
3. Open a **pull request** into `main`. Its description must contain these three headings, or a check fails: `## Acceptance Criteria Checklist`, `## Migration / Data Notes`, `## Test Evidence`.
4. Two automatic checks run, `validate-pr-body` and `quality-checks`. Both must pass.
5. **Joseph approves and merges.** Don't merge your own pull request, force-push, or rewrite history.
6. Keep pull requests small, and say in plain words what changed and how you checked it.

**What a push does:** it does not change taam.im. Vercel does build a copy of the *original editor*, at its own vercel.app address, for every pushed branch and every merge into `main`. On December 30 and 31, 2026 those test builds failed, even with no change to the editor's code. That check isn't required, so it doesn't block a merge.

## What you can't reach

| Not reachable | What to do |
| --- | --- |
| Reviewers' answers | Joseph will send a private view-only link separately. It shows each person's answers, flags and comments as they come in. Don't share it or put it in Git. |
| Cloudflare: the live site and its database | Send a pull request. Joseph's side puts it live. |
| The Mac mini and its training data | Ask Joseph for a run or a file. |
| `key.json`, the model's readings of the review words | Ask Joseph, and only if you are **not** reviewing words yourself. |

## Good open tasks

1. **Make the model run from a clean copy:** one settings file for folders, one list of Python packages, and a script that downloads the photos and texts.
2. **Measure the Aramaic accuracy.** The script is written and tested with made-up answers. It now needs a run on the real ones, by someone who isn't reviewing words. See `model/aramaic-accuracy/`.
3. **Find out why reḇiyaʻ is missed** (84% found). Is it the cutting, the labels, or faint dots?
4. **Keep meteg in the original editor.** Its text reader (`packages/core/src/unicode.ts`) drops meteg and silluq (U+05BD). Ask Joseph before changing saved data.
5. **Repeat the pattern counts on Vat.ebr.19**, to see whether a second scribe does the same.
6. **Make the review site's tests run anywhere.** `tests/*.cjs` have fixed paths from one machine.

Ask Joseph first about changing how the Hebrew hint works, and about sending model readings into the editor.
