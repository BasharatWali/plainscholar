# tidelog

<!-- Fictional tool, written for testing. -->

tidelog is a command-line tool that converts raw tide-gauge files (`.tgf`) to CSV, fills short gaps and lists the long ones. The [format notes](https://example.com/tgf) describe `.tgf` files.

It processes one year of 6-minute readings (87,600 rows) in about 4 seconds on a 2021 laptop.

## Installation

tidelog requires Python 3.10 or newer. Windows is not supported yet.

```bash
pip install tidelog
```

## Usage

Pass the gauge file and the number of the station you want:

```bash
tidelog convert harbor.tgf --station 12 --out harbor.csv
```

This writes two files: `harbor.csv` and `gaps.csv`. Without `--station`, the tool stops with the error `no station given`.

### Options

| Option | Default | Meaning |
|---|---|---|
| `--station` | none | station number in the file |
| `--out` | `out.csv` | output file |
| `--datum` | `MLLW` | height reference |

## Gaps

Gaps shorter than 30 minutes are filled by linear interpolation; longer gaps are left empty and listed in `gaps.csv`. We chose linear interpolation because spline fits overshot at high tide in our tests.

## Clock drift

If the clock on the gauge drifted, the times may be off by a few minutes; tidelog can't detect this.
