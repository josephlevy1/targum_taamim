# Taam.im: the ṭeʻamim of Targum Onqelos

Targum Onqelos, the Aramaic translation of the Tora, was sung with ṭeʻamim (cantillation marks). Few manuscripts write those marks on the Aramaic, and this project has found no complete, checked text of them. Taam.im is working toward one.

**The direction:** read the marks from old manuscripts that contain them, and have people who know ṭeʻamim check the readings. The project began as an editor that *guesses* the Aramaic marks by copying them over from the Hebrew verse. Now the manuscripts come first.

**[Mark a few words at taam.im](https://taam.im).** You only need a name, not an account.

## How it works

1. **Learn from the Hebrew.** Some manuscripts write each Hebrew verse followed by its Targum, in one scribe's hand, with ṭeʻamim on both. The Hebrew marks are already known, so a small image model can learn that scribe's marks without anyone labelling them by hand.
2. **Read the Aramaic.** The same model then reads the marks on the Targum in the same manuscript. The main source is [Vat.ebr.448](https://digi.vatlib.it/view/MSS_Vat.ebr.448) in the Vatican Library, and the second is Vat.ebr.19.
3. **Ask people.** At taam.im, reviewers see photos of Aramaic words and mark what they see. Their answers show how accurate the model is.
4. **Bring the editor back.** The aim is for the model's readings to appear in the original editor as suggestions that a person accepts or corrects.

## Where things stand

As of December 31, 2026:

| Part | Status |
| --- | --- |
| Review site at [taam.im](https://taam.im) | Live, with 2,130 Aramaic words from two manuscripts |
| Reading the marks on Hebrew | 94.6% of words exactly right, on pages the model never saw |
| Reading the marks on **Aramaic** | **Accuracy not measured yet.** It needs more reviewers' answers. Don't assume the Hebrew figure carries over. |
| Using the Hebrew verse as a hint for unclear Aramaic marks | Built, but not proven to help |
| Original editor | Switched off at taam.im for now. The code is still here. |
| Model readings in the editor | Not built |

Next: collect enough answers to measure the Aramaic accuracy, then decide whether the Hebrew hint is worth using and how the readings should go into the editor.

## What's in this repo

| Folder | What it is |
| --- | --- |
| [`taamim-reader/`](taamim-reader/README.md) | **The current work.** Start with its guide: results, rules, setup and open tasks. |
| [`taamim-reader/review-site/`](taamim-reader/review-site/README.md) | The review site at taam.im |
| `taamim-reader/model/` | The code that finds, cuts and reads the marks |
| `apps/`, `packages/`, `config/`, `scripts/` | The original editor. See [`docs/editor.md`](docs/editor.md). |
| `data/` | Imported texts and older page scans used by the editor |
| `docs/` | Editor documents. Finished plans and reports from February 2026 are in [`docs/archive/`](docs/archive/README.md). |

## Run it on your computer

- **Review site:** needs Node 22. Follow [these steps](taamim-reader/README.md#review-site).
- **Original editor:** needs Node 22 and pnpm 9.15.4. Run `pnpm install`, then `pnpm dev`, and open http://localhost:3000. Details are in [`docs/editor.md`](docs/editor.md).
- **Model:** doesn't run from a clean copy yet. [What it needs](taamim-reader/README.md#model) is written down.

## Contributing

Read [how to contribute](taamim-reader/README.md#how-to-contribute) and the [rules](taamim-reader/README.md#decisions-and-rules) first. Make one branch per change, then open a pull request into `main`.

**This repo is public.** Never commit manuscript photos, cropped letters, reviewers' names or answers, private links, keys, or the model's readings of the review words.

## Sources

- **Manuscript photos** on the review site load from the [Vatican Library](https://digi.vatlib.it). New photos aren't stored here.
- **Hebrew text with ṭeʻamim:** the Westminster Leningrad Codex, through the `morphhb` package.
- **Targum Onqelos text:** Sefaria's public export, and the editor's own import.
