# The Hebrew hint

A separate step after the picture model (`bm_mwide.pt`). It doesn't change or retrain that model. **It hasn't been shown to be more accurate on Aramaic yet.** That needs reviewers' answers, so every word keeps both readings: from the picture alone, and with the hint.

## How it works

1. `halign.py` matches each Hebrew word to its Targum word or words by meaning and order. It learns a word list from the whole Torah, and allows one Hebrew word to become two or three.
2. `hint.py` learns two things from the model's own readings of 168 pages of Vat.ebr.448, never from images 60-75: which mark to expect given the Hebrew one, and which letter it falls on given the Aramaic stress.
3. The two are weighed together. The less sure the picture is, the more the Hebrew counts. When the picture is at least 80% sure, it is never overruled. If it differs from the Hebrew, it is flagged for a person.

## Setting the strength

`htune.py` takes 831 clear Targum words from 32 pages that the test hint didn't learn from, wears their pictures down by computer, and checks how often the original reading is recovered (`hint-strength.txt`). Strength 0.5 is used because it is the strongest setting tried that didn't lose marks where the Targum really differs from the Hebrew. This is artificial wear, not real unclear ink, so the gains there are not an accuracy figure.

## Results on the review words

| | Vat.ebr.448 (1,000 words) | Vat.ebr.19 (1,130 words) |
| --- | --- | --- |
| Changed to a different mark by the hint | 51 | 165 |
| Clear, but differs from the Hebrew: flagged | 61 | 83 |
| Unclear and fits no likely mark: flagged | 19 | 65 |

The hint was learnt from Vat.ebr.448 only. The readings themselves are not in Git, because reviewers could see them.

`hreview.py` and `hreview19.py` make the readings. Like the other model scripts, these expect everything in one working folder and don't run from a clean copy yet.
