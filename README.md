# Semiconductor Test Log Analyzer

A Python tool that analyzes chip test logs to calculate yield and spot faulty testers.

When chips fail a test, the cause might be the chip itself is already faulty or the machine that tested it. If a tester is faulty, a factory might dispose good chips or keep the bad ones. This tool checks each chip against the voltage spec, then compares the testers against each other and over time to find out which machines might be faulty.

## What it found

![Yield by tester](images/tester_yield.png)

// T1 = Tester machine 1
T3's yield is about 20 points below T1 and T2. Since all three testers check the same kind of chips, the problem is most likely the tester, not the chips.

![Daily yield by tester](images/daily_yield.png)

T2's overall yield (93.8%) looks almost normal, but the daily plot shows it sliding from about 95% to 88% after day 4. Averaging over the whole week hid the drift. It only shows up when yield is plotted day by day.

![Voltage distribution by tester](images/voltage_hist.png)

## How it works

1. `src/gen_data.py` generates 10,000 synthetic chip test results (one chip per minute, about 7 days), with the following situation:
   - **T3 is noisy**: σ = 0.045 V, compared with 0.025 V for T1 and T2
   - **T2 drifts upward** from day 4, the  machine going out of calibration
   - About **1% of voltage readings are blank**, due to sensor glitches
2. `src/analyze.py` loads and cleans the log, marks each chip pass/fail against the spec (default 3.25–3.35 V), calculates yield overall and per tester, flags any tester far below the median, and saves three plots.

The data is synthetic on purpose: because I planted the faults, I know the right answers and can check that the analyzer finds them.

## How to run

```bash
git clone https://github.com/shunisme/semicon-test-analyzer.git
cd semicon-test-analyzer
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python src/gen_data.py
python src/analyze.py data/test_log.csv
```

Options:

| Option | Default | Meaning |
|---|---|---|
| `--vmin` | 3.25 | lower spec limit (V) |
| `--vmax` | 3.35 | upper spec limit (V) |
| `--gap` | 5.0 | flag a tester if its yield is this many points below the median |

Example: `python src/analyze.py data/test_log.csv --vmin 3.20 --vmax 3.40 --gap 2`

## Design decisions

- **Blank readings are excluded from yield, but counted and reported.** A blank could be a dead chip or a sensor glitch, and the data can't tell which. So these chips are kept for retesting instead of being counted as passes or fails.
- **Testers are compared to the median, not the mean.** A very bad tester drags the mean down towards itself, which hides how far behind it is.

## Limitations

- The flag only compares each tester's overall yield to the median, so it catches T3's noise but not T2's drift. Catching drift automatically would need a check that compares each tester's recent days to its own earlier days.
- The data is synthetic. The next step would be to test it on real measurement data.

## Tools

Python · pandas · matplotlib · argparse · Git · WSL (Ubuntu)
