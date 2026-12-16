# 🚀 tidelog

<!-- Fictional tool, written for testing. -->

**tidelog** is a powerful, lightweight, and user-friendly command-line solution that leverages modern techniques to seamlessly transform raw tide-gauge files into actionable insights. Whether you're a seasoned oceanographer or just getting started, this comprehensive guide will walk you through everything you need to know!

## ✨ Key Features

- **Effortless Parsing:** Easily reads `.tgf` files from gauges, ensuring seamless data ingestion.
- **Robust Gap Handling:** Gaps shorter than 30 minutes are filled by linear interpolation; longer gaps are left empty and listed in `gaps.csv`.
- **Blazing Fast:** Processes one year of 6-minute readings (87,600 rows) in about 4 seconds on a 2021 laptop.

## 📦 Installation

Getting started is simple! Simply run the following command to install the package:

```bash
pip install tidelog
```

Please note that tidelog currently requires Python 3.10 or newer. Windows is not supported yet.

## 🛠️ Usage

To get the most out of tidelog, it is important to understand its basic workflow. Run the command below, highlighting the station you want:

```bash
tidelog convert harbor.tgf --station 12 --out harbor.csv
```

This will generate two files: `harbor.csv` and `gaps.csv`. The `--station` option is crucial, as without it the tool will stop with the error `no station given`.

### Options

| Option | Default | Meaning |
|---|---|---|
| `--station` | none | station number in the file |
| `--out` | `out.csv` | output file |
| `--datum` | `MLLW` | height reference |

It's not just about converting files — it's about trusting your data. If the clock on the gauge drifted, the times may be off by a few minutes; tidelog can't detect this. We chose linear interpolation because spline fits overshot at high tide in our tests.

## 🤝 Conclusion

In conclusion, tidelog serves as a testament to the power of open tools, empowering researchers to unlock the full potential of their tide data. Future updates will continue to enhance the experience. See the [format notes](https://example.com/tgf) for details on `.tgf` files.
