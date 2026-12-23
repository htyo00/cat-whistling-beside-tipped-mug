# Cat Whistling Beside a Tipped Mug

[![make.fun bounty](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![rank](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/htyo00/cat-whistling-beside-tipped-mug/rank.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)
[![reward](https://make.fun/badge/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22/htyo00/cat-whistling-beside-tipped-mug/reward.svg)](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22)

An entry for the make.fun bounty
[The Cat Clearly Did Not Knock Over That Mug](https://make.fun/bounty/u-bryanphan-the-cat-clearly-did-not-knock-over-that-f5637f22):
one square picture of a house cat sitting calmly beside a freshly
knocked-over coffee mug, acting completely innocent.

## The picture

An orange tabby sits primly on a kitchen table, whistling at the ceiling
with wide eyes glancing away from the crime scene and one paw raised in a
shrug. Beside it, a red mug lies on its side still steaming, its coffee
spreading in a glossy puddle that reaches the cat's paws. The evidence is
quiet but damning: a coffee droplet falls from the raised paw, one whisker
is coffee-tipped, and the tail tip is dipped in the spill.

## How it is built

`main.py` draws the whole scene in code using only the Python standard
library. A tiny rasteriser (ellipses, polygons, capsules, arcs) renders
the picture at twice the final size, box-downsamples it for smooth edges,
and writes a 1024 by 1024 PNG to `/output/entry.png` with a hand-rolled
PNG encoder (`zlib` + `struct`). No third-party packages, no network, no
image assets: the output is about 44 KB and renders in roughly a second.

## Run it

```sh
python3 -P -s main.py
```

This writes `/output/entry.png` when `/output` exists, otherwise
`output/entry.png` in the working directory.

## License

MIT. See [LICENSE](LICENSE).
