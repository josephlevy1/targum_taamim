# Review site (live at taam.im)

A Cloudflare Worker (`src/worker.js`) with a D1 database. Anyone can open `/`, type a name and mark words. The results, view-only and backup addresses are private, and are Worker secrets that are not in this repo. The view-only page shows every reviewer's answers as they come in, without the model's readings. Deleting the secret `VIEWER` switches it off without touching the other links.

**Joseph's rule: never remove or filter out answers that look faulty.**

## Run it on your own computer

Needs Node 22. This uses a throwaway local database, not the real one.

```bash
cd taamim-reader/review-site
npm install
printf 'INVITE=local-invite-123\nADMIN=local-admin-12345\nBACKUP_KEY=local-backup-123\nVIEWER=local-viewer-123\n' > .dev.vars
npx wrangler d1 migrations apply marks-check --local
npx wrangler dev --port 8125
```

Open http://localhost:8125/ to review, and http://localhost:8125/a/local-admin-12345/ for the results page, and http://localhost:8125/v/local-viewer-123/ for the view-only page. The photos come from the Vatican Library's server, so you need to be online.

`public/key.json` (what the model and the old site read for each review word) is left out of Git, because this repo is public and reviewers could look. Without it, the results page can't compare people's answers with the model.

## Putting a change live

Only Joseph's side can do this: it needs their Cloudflare account. A push or merge here does **not** update taam.im. **Whoever deploys must first put `key.json` back in `public/`**, or the live results page loses its comparison. Database changes in `migrations/` are applied before the Worker.

## Answer format

- Answer = mark names joined by `+`, or `NONE`, `UNCLEAR`, `CROP` (bad picture). A trailing `*` means it was given after opening the results, and is counted separately.
- `MERKHA` means "merkha, meteg or silluq, not told apart": every answer before 2026-12-31 17:30 ET, and the "or meteg?" button. `MERKHA_ONLY` and `METEG` (meteg or silluq) are the separated answers.
- Buttons show Joseph's Sephardic names; the stored codes are the standard names. **"Qadma or azla" is one button since 2026-12-31 17:56 ET, stored as `QADMA_AZLA` (not told apart).** Earlier answers stay as stored: `PASHTA` is the old "Qadma" button and `QADMA` the old "Azla" button. Count all three as one mark when scoring. Before 17:45 ET that day, the button named "Qadma" stored `QADMA`.
- The box "Type a mark" finds a mark by its button name, other common names and spellings, or Hebrew. The names are in `ALSO` in `public/index.html`. It only chooses a button, so it adds nothing to the format.
- The box "Type a letter" does the same for the letter the mark is on. After a mark is typed, the cursor moves there by itself. It lists only the letters in the word, by name (`AB` in `public/index.html`), Hebrew letter or number, and stores the same `letters` value as clicking the letter.
- `SHALSHELET`, `MERKHA_KEFULA` and `QARNEY_PARA` had no button before that time, and were recorded as `OTHER`.
- `letters` = which letter each mark is on, by its place in the word counted from 0, joined by `+` in the same order as the marks. `?` = not sure, `-` or empty = not said. It means the letter the mark belongs to, not the nearest one: ink often drifts left. A mark written at the edge of the word gets the edge letter (see `../model/aramaic-rules/`). A note beside the letters has said this since the pull request "Say which letter to pick for a mark on the review site" (121) went live on 2026-12-31 at 20:16:33 ET (2027-01-01 01:16:33 UTC), for pages opened or refreshed after that; before that, people were only asked which letter the mark "sits on", so earlier answers may follow the nearest ink. They stay as stored. It always follows the printed spelling (`t` in `words.json`), which can differ from the scribe's, even where the site shows corrected letters (see below).
- Flags, comments and maqqafs are kept apart from answers, in the table `notes`: one row per person and word, with `flag` (possible manuscript error, 0 or 1), `comment` (up to 100 characters) and `maqaf` (the person sees a maqqaf after the word, 0 or 1). A word can have a note and no answer.
- **Maqqaf** is not a mark in the answer. A word joined to the next one usually has no ṭaʻam of its own, and `NONE` is still the right answer for it. It can also carry a mark and a maqqaf. `maqaf` 0 means "not said", not "no maqqaf": the button did not exist at first, and nobody is asked about it. In the downloads it is the last item of each note, and a field in `answers.jsonl`. On the page it can be clicked, typed by name, or switched with the `-` key.

## Phones

On touch screens under 900 pixels wide, the photo and letters stay on screen while people scroll, so that part is kept short: the "Type a letter" box and the keyboard hints are left out, and the note about the letter takes the place of the line about the photo until a letter is chosen. Keep it short when adding anything there. `tests/phone.cjs` checks the height.

## Shading

The photo is shaded outside the word. "Turn shading off" removes the shading and the outline, and a bar under the photo shows where the word is. The choice is kept in that browser only, and isn't saved with answers.

## The words

- `w001`-`w200`: test words, Vat.ebr.448. `w201`-`w1000`: training words from the same pages.
- `w1001`-`w2130`: Vat.ebr.19 (`b` is "19", `o` is the id in `../model/vatican-19/words.json`). Those with `s`: 1 are test words.
- Keep test words, and the pages they are on, out of all training.

### Where the scribe's letters differ

The letters under a photo come from a printed Onqelos text, not from the scan. For Genesis that text was imported by the old site from Mechon Mamre, which spells Yaʻaqov with a vav (יעקוב). Vat.ebr.448 has no vav in any of the 21 places here. It also writes the divine name with three yods where the printed text has two. Such words carry extra fields:

- `m`: the letters to show, as in the manuscript. Without it, `t` is shown.
- `i`: for each letter of `m`, its place in `t`. Left out when the places simply count up from 0.
- `ab`: the letters actually written, when the scribe shortened the word. The site then shows the full word with a note.

**Never change `t`, and never renumber**, because saved answers, `key.json` and the model scripts depend on it. An answer that put a mark on the removed vav is kept, and still shows as the vav.

Checked by eye against the scans on 2026-12-31: every Yaʻaqov and divine name, and every word of three or more printed letters for shortening. Other spelling differences, such as a yod or vav the scribe added, were seen but are not recorded yet. In Vat.ebr.19 the divine name is two yods with a curled stroke above, so it stays as two. `w234` is boxed on the end of the word before, because the scribe left the divine name out there.

## Word order

Set once when a person starts, and stored with them (`reviewers.plan`). Words `w001`-`w010` are shared by everyone and mixed into the first 20. Then come the test words with the fewest answers, then the training words with the fewest. Words with 3 or more answers come last. Every fourth word is from Vat.ebr.19. People who started on earlier versions keep the order they had.

## Other files

- `mini/backup.mjs`: makes the hourly copy of all answers. It reads its key from a local file named `key`, which is not in Git.
- `tests/*.cjs`: browser tests written for the machine they were made on. The paths at the top need changing before they run elsewhere. `tests/letter.cjs` runs from any copy of the repo: `node tests/letter.cjs`.
