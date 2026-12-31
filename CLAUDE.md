# Taam.im

Read `taamim-reader/README.md` before starting: it has the goal, decisions, rules, current status, setup and open tasks. General working rules for this repo are in `agent.md`.

The rules that matter most:

- This repo is public. Never commit manuscript photos, cropped letters, reviewers' names or answers, private links, keys, or `key.json` (the model's readings of the review words).
- Never remove or filter out a reviewer's answer.
- Keep the test pages out of training: Vat.ebr.448 images 60-75, and `test_pages` in `taamim-reader/model/vatican-19/pages.json`.
- One branch per change, then a pull request that Joseph approves. Never push to `main`, merge your own pull request, or force-push.
- The Hebrew hint (`taamim-reader/model/hebrew-hint/`) is built but not proven on Aramaic. Always keep the picture-only reading beside it, and don't tune it on the test words.
- On the site, "Qadma or azla" is one button, stored as `QADMA_AZLA`. Answers from before 2026-12-31 17:56 ET can be `PASHTA` (Joseph's Qadma) or `QADMA` (Joseph's Azla): leave them as stored.
