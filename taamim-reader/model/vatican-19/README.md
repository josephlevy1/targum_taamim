# Vat.ebr.19: Targum word boxes
words.json has the same form as the Vat.ebr.448 file: base + pages[p] + "/" + g (x,y,w,h in full-size pixels) + "/full/0/default.jpg"; l and r are the word's left and right edges in percent of the crop, ar = w/h. Extra fields: fit (letter match, closer to 0 is better) and test.
1130 words from 60 images (Leviticus, Numbers, Deuteronomy). 260 words are on 15 test images; keep those images out of all future training.
Check: 50 random words checked by Claude, 48 boxes held the right word; the 2 bad ones had fit -0.71, and everything below -0.65 was then dropped. Text is the printed Onqelos, so spelling can differ.
pages.json: test images, and the images whose HEBREW letters trained the models mboth and mwide (no Targum word was ever used in training). 448-only models never saw this manuscript.
