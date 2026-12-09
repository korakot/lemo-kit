# lemo-kit

A small add-on for [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) (film styles for coding agents, by Lemomo / LemoLab). It is not a fork: it keeps a pinned upstream commit, a few patches, and scripts. Goal: short 5–10 s clips that students can make quickly in class.

## Use

```bash
git clone https://github.com/korakot/lemo-kit
sh lemo-kit/setup.sh ~/lemo-opuscar
```

`setup.sh` clones Lemo-Opuscar at the commit in `UPSTREAM` and applies `patches/`. Then install Lemo's own tiers as its README says (Node 20+, ffmpeg 7+, Python 3.11–3.13).

## Patches

| patch | env var | what it does |
| --- | --- | --- |
| `01-max-duration` | `LEMO_MAX_DUR=10` | `core/render/video.mjs` renders only the first N seconds of a demo |
| `02-asr-warn-only` | `LEMO_ASR_SOFT=1` | the Whisper speech check reports misheard lines but does not stop the build |

`mkdirs.sh` (run by `setup.sh` and the benchmark) creates folders some demos write into without creating them (`demo/out/`, a few `music/stems/`); without it ascii-crt, impasto, papercut-red and stained-glass fail on a fresh clone.

Planned: one TTS for every demo (offline), cached fonts and downloads so builds work without the internet.

## Benchmark

`bench/run.py` runs every style's own `build.sh` one at a time with a 10 s cap, and `bench/results_csv.py` turns the logs into a CSV (render seconds per 10 s of film at 24 fps). On a Mac mini M2 most flat styles render 10 s in under 10 s, and every style family has at least one that does.

## Licence

The nearest `LICENSE` file applies.

| folder | licence |
| --- | --- |
| everything (`patches/`, `bench/`, `styles/`, scripts) | MIT (`LICENSE`) |
| `adapted/` (styles based on a Lemo-Opuscar style) | CC BY-NC 4.0 for docs and pictures, credit Lemo (`adapted/LICENSE`); their code stays MIT |

Lemo-Opuscar itself is not included; its code is MIT and its docs CC BY-NC 4.0 ([LICENSE](https://github.com/lemomo-ai/lemo-opuscar/blob/main/LICENSE)).

## Downloads cache

Each demo's `build.sh` downloads fonts, footage and images before it can render. The cache keeps one `<slug>.tar` per style holding just those downloads, plus the style's CREDITS. Every licence is free (PD, CC0, CC BY, OFL, MIT, Apache, ODbL), and CC BY / ODbL need the attribution that CREDITS gives.

```bash
sh setup.sh fetch fast                  # the 11 fast styles (cache/FAST), about 135 MB
sh setup.sh fetch city-symphony newsreel
sh setup.sh fetch all                   # 96 styles, 5.6 GB, mostly archive footage
```

The files come from Release [`cache-v1`](https://github.com/korakot/lemo-kit/releases/tag/cache-v1), published 9 Dec 2026. The command checks each tar's sha256, then unpacks it into `$LEMO_DIR` (default `~/lemo-opuscar`).

To build the cache from a checkout where the demos have run: `sh cache/pack.sh <lemo-dir> <out-dir> [slug…]`. `cache/classify.py` decides which ignored files are downloads and which are build outputs.
