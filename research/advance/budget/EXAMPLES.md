# Inverse decoder examples

Use Python 3.10 or newer. The only files needed are [decode.py](decode.py) and [data/decoder.csv.gz](data/decoder.csv.gz). Keep the data subdirectory next to the script, or pass the table location with `--table`. These commands are relative to the langton-three project root.

The first argument is the exact five-window cost, at least 3795. A ray contains all anchors $(x_0-2n,y_0-2n)$ for nonnegative integers $n$. Each point gives an absolute anchor and the earliest permanent onset. Empty inverse images return exit code 1. Malformed or out-of-scope input returns exit code 2. A valid nonempty answer returns exit code 0. All text blocks below give the complete standard output.

## One placement from two window counts

```sh
python -B advance/budget/decode.py 8012 --n18 803420
```

```text
POINT mask=0x453A x=-15599 y=-15570 E=1724987
```

## The full half-ray at cost 8011

```sh
python -B advance/budget/decode.py 8011 --n18 255374
```

```text
RAY mask=0x8FB5 x0=-127 y0=-104 dx=-2 dy=-2 n>=0
```

## One absolute position from the onset and length six

```sh
python -B advance/budget/decode.py 8011 --n6 32002 --onset 303350
```

```text
POINT mask=0x8FB5 x=-143 y=-120 E=303350
```

## The same position using the longer count and the onset

```sh
python -B advance/budget/decode.py 8011 --n18 255374 --onset 303350
```

```text
POINT mask=0x8FB5 x=-143 y=-120 E=303350
```

## The last cost where the onset alone leaves two possibilities

```sh
python -B advance/budget/decode.py 6622 --onset 1361055
```

```text
POINT mask=0x9387 x=-21668 y=-21642 E=1361055
POINT mask=0xE8C1 x=-12190 y=-12167 E=1361055
```

## Choosing one by its length-six count

```sh
python -B advance/budget/decode.py 6622 --n6 26625 --onset 1361055
```

```text
POINT mask=0x9387 x=-21668 y=-21642 E=1361055
```

## Choosing the other by its length-six count

```sh
python -B advance/budget/decode.py 6622 --n6 44747 --onset 1361055
```

```text
POINT mask=0xE8C1 x=-12190 y=-12167 E=1361055
```

## Four indistinguishable placements at the boundary

```sh
python -B advance/budget/decode.py 3795 --n18 122684
```

```text
POINT mask=0x4504 x=-63 y=-37 E=139812
POINT mask=0x8A09 x=-64 y=-37 E=139812
POINT mask=0x8A18 x=-64 y=-37 E=139812
POINT mask=0x8A19 x=-64 y=-37 E=139812
```

## An impossible count

```sh
python -B advance/budget/decode.py 8012 --n18 0
```

```text
NO PREIMAGE
```

## An impossible onset on the indicated ray

```sh
python -B advance/budget/decode.py 8011 --n18 255374 --onset 303351
```

```text
NO PREIMAGE
```

## Checks

Run `python -B advance/budget/test_decode.py` to compare these examples byte for byte, check all isolated high-cost points and all ordinary roots, and test arbitrary-size translations. The [inverse proof](HIGH.md) describes the supporting certificates.
