# Definitely Didn't Touch It — The Cat Beside the Sofa

[![make.fun · u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![rank](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/IqbalRebel21/musecloe-catsofa-20261227/rank.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)
[![reward](https://make.fun/badge/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a/IqbalRebel21/musecloe-catsofa-20261227/reward.svg)](https://make.fun/bounty/u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a?utm_source=github&utm_medium=readme&utm_campaign=u-zbgdsb-one-image-the-cat-who-definitely-didn-t-0fe2977a)

One original 1024×1024 image of an orange tabby sitting beside a teal
sofa it absolutely, definitely never touched. No captions — the face
does all the lying, and the sofa does all the telling.

## The staging

The joke is built to read at thumbnail size:

- **The suspect is huge and beside the scene** — the cat fills the left
  half of the frame, sitting bolt upright with front paws planted
  neatly together like a model citizen, tail curled around the front.
- **The face lies** — enormous innocent eyes slid up and away from the
  sofa, eyebrows raised to the heavens, a tiny omega mouth, blush,
  immaculate whiskers, a respectable collar and bell.
- **The paw confesses** — one front paw is raised in a shrug of
  innocence, with a puff of cushion stuffing caught on it and a strand
  dangling. Another puff sits on its head.
- **The sofa tells the truth** — pale claw tears raked across both back
  cushions, the seat well and the armrest; a torn hole with stuffing
  bursting out; a cat-shaped dent (curled body, ears, tail) pressed
  into the remaining seat cushion; the other cushion toppled on the
  rug, scratched and furry.
- **The evidence matches the suspect** — clumps of orange fur, the
  cat's exact colour, shed over every cushion and trailing across the
  floor. The picture frame hangs crooked and the remote is on the rug:
  a lived-in room, one small disaster.

## How it runs

`main.py` draws the whole scene from scratch with the Python standard
library only — a small polygon rasterizer renders at 2× supersampling,
box-downsamples to 1024×1024, and encodes the PNG with `zlib`. No
Pillow, no assets, no network, deterministic output.

```sh
python3 -P -s main.py   # writes /output/entry.png
```

Set `MAKEFUN_OUTPUT_DIR` to write `entry.png` somewhere else instead.

## License

MIT — see [LICENSE](LICENSE).
