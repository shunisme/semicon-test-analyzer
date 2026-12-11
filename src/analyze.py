import pandas as pd
import matplotlib.pyplot as plt

DATAFILE = "data/test_log.csv"
VMIN = 3.25   # lower spec limit (V)
VMAX = 3.35   # upper spec limit (V)


def load_data(path):
    """Read the test log CSV and return a cleaned DataFrame."""
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    n_missing = df["voltage"].isna().sum()
    print(f"Missing voltages: {n_missing}")
    df["voltage_missing"] = df["voltage"].isna()
    return df


def add_pass_fail(df):
    """Add a True/False 'passed' column using the voltage spec."""
    # TODO 1: True if voltage is between VMIN and VMAX (inclusive)
    df["passed"] = (df["voltage"] >= VMIN) & (df["voltage"] <= VMAX)
    return df


def compute_yield(df):
    """Return yield % using only chips that have a voltage reading."""
    measured = df[~df["voltage_missing"]]

    # TODO 2: count how many measured chips passed
    n_pass = measured["passed"].sum()

    # TODO 3: yield = passed / measured × 100
    yield_pct = (n_pass / len(measured)) * 100

    return yield_pct

def yield_by_tester(df):
    """Return yield % for each tester, using measured chips only."""
    measured = df[~df["voltage_missing"]]

    # TODO 1: group by tester, take the mean of "passed", then × 100
    per_tester = measured.groupby("tester")["passed"].mean() * 100

    return per_tester

def plot_voltage_hist(df, outpath):
    """Histogram of measured voltages, with spec limits marked."""
    measured = df[~df["voltage_missing"]]

    plt.figure(figsize=(8, 5))

    # TODO 1: draw a histogram of the measured voltages, with 60 bins
    for tester, group in measured.groupby("tester"):
        plt.hist(group["voltage"], bins=60, range=(3.10, 3.45), alpha=0.5, label=tester)

    # TODO 2: add the second red dashed line, at VMAX
    plt.axvline(VMIN, color="red", linestyle="--", label="Spec limits")
    plt.axvline(VMAX, color="red", linestyle="--")

    plt.xlabel("Voltage (V)")
    plt.ylabel("Number of chips")
    plt.title("Voltage distribution (measured chips)")
    plt.legend()
    plt.savefig(outpath, dpi=150)
    plt.close()
    print(f"Saved {outpath}")

def plot_daily_yield(df, outpath):
    """Line plot of yield per day, one line per tester."""
    measured = df[~df["voltage_missing"]].copy()

    # TODO 1: add a "day" column holding the day number (1-7) from timestamp
    measured["day"] =measured["timestamp"].dt.day

    # TODO 2: yield % for every (day, tester) pair
    daily = measured.groupby(["day", "tester"])["passed"].mean() * 100

    daily = daily.unstack("tester")   # rows = days, columns = T1/T2/T3

    plt.figure(figsize=(8, 5))
    for tester in daily.columns:
        plt.plot(daily.index, daily[tester], marker="o", label=tester)

    plt.xlabel("Day")
    plt.ylabel("Yield (%)")
    plt.title("Daily yield by tester")
    plt.legend()
    plt.grid(True, alpha=0.3)
    plt.savefig(outpath, dpi=150)
    plt.close()
    print(f"Saved {outpath}")

def plot_tester_yield(df, outpath):
    """Bar chart of yield per tester, with the overall yield marked."""
    # TODO 1: get the per-tester yields (you already wrote a function for this!)
    per_tester = yield_by_tester(df)

    overall = compute_yield(df)

    plt.figure(figsize=(6, 5))

    # TODO 2: draw the bars - tester names on the x-axis, yields as the heights
    bars = plt.bar(per_tester.index, per_tester.values)
    plt.bar_label(bars, fmt="%.1f%%")
    plt.axhline(overall, color="gray", linestyle="--", label=f"Overall: {overall:.1f}%")
    plt.ylim(0, 100)
    plt.xlabel("Tester")
    plt.ylabel("Yield (%)")
    plt.title("Yield by tester")
    plt.legend()
    plt.savefig(outpath, dpi=150)
    plt.close()
    print(f"Saved {outpath}")

if __name__ == "__main__":
    df = load_data(DATAFILE)
    df = add_pass_fail(df)

    y = compute_yield(df)
    print(f"Yield (measured chips only): {y:.2f}%")

    per_tester = yield_by_tester(df)
    print("\nYield by tester:")
    print(per_tester.round(2))

    # TODO 2: find the tester with the LOWEST yield
    worst = per_tester.idxmin()
    print(f"Worst tester: {worst} ({per_tester[worst]:.2f}%)")
    plot_voltage_hist(df, "output/voltage_hist.png")
    plot_daily_yield(df, "output/daily_yield.png")
    plot_tester_yield(df, "output/tester_yield.png")