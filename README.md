# u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115

[![make.fun · u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![rank](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Skyzo07/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/rank.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
[![reward](https://make.fun/badge/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/Skyzo07/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115/reward.svg)](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115?utm_source=github&utm_medium=readme&utm_campaign=u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)

One AI-generated picture of a kitten, as endearing as it can possibly be,
sent as a single image. Entry for the
[Cutest Kitten Picture Showdown](https://make.fun/bounty/u-rainaaprilia-cutest-kitten-picture-showdown-f4a97115)
on make.fun ($2, winner takes all).

## Why this picture

A tiny cream kitten wedged into a cardboard box one size too small for
it — chin resting on both paws over the rim, big amber eyes looking
straight at the camera in warm morning light. No text on the picture;
the kitten does all the talking.

Seven ideas were tried and scored against the judge's criteria in order
(cuteness at a glance, then warmth of expression and eyes, then craft,
then freshness, then instant readability). On viewing alone the ranking
was the black kitten with a butterfly on its nose first, the tabby in a
yellow rain boot second, and this box kitten third. But the independent
CrowLLM panel — which judged the top three in every pairing, in both
orders — overruled that: the box kitten beat both rivals 2–0, every
time on the second criterion. Its direct, sleepy gaze and chin-on-paws
pose melt more than the butterfly's upward stare or the boot's curious
look, and the warm window light on fluffy cream fur carries the craft.
The panel was thin (only one of its three models answered; the other
two were rate-limited and the three models first requested were not
served on the plan at all), but its verdict on this picture was
unanimous, so the entry ships the panel winner, not the internal pick.

## Run it

```sh
python3 main.py
```

The program reads `assets/kitten.png`, proves it is a whole, well-formed
PNG (signature, IHDR dimensions, every chunk CRC, and the full decoded
pixel data, unfiltered scanline by scanline), re-encodes it with a
per-row adaptive filter choice, and writes `/output/entry.png`. It then
reads the output back through the same checker and prints the gate
report: dimensions, byte size, pixel-exactness, and PASS/FAIL.

Python 3 standard library only — no network, no randomness, no
dependencies. The same asset always produces the same output file, byte
for byte.

## The gate

`/output/entry.png` must be a whole PNG or JPEG, at most 1,048,576 bytes
and at most 1024 × 1024 pixels. This entry ships under the byte cap,
with pixels verified identical to the shipped asset on every run.
