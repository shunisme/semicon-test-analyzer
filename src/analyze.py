import argparse
import os
import pandas as pd
import matplotlib.pyplot as plt


def load_data(path):
    """Read the test log CSV and return a cleaned DataFrame."""
    df = pd.read_csv(path)
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    n_missing = df["voltage"].isna().sum()
    print(f"Missing voltages: {n_missing}")
    df["voltage_missing"] = df["voltage"].isna()
    return df


def add_pass_fail(df, vmin, vmax):
    """Add a True/False 'passed' column using the voltage spec."""
    # TODO A: same rule as before, but use the parameters vmin and vmax
    df["passed"] = (df["voltage"] >= vmin) & (df["voltage"] <= vmax)
    return df


def compute_yield(df):
    """Return yield % using only chips that have a voltage reading."""
    measured = df[~df["voltage_missing"]]
    n_pass = measured["passed"].sum()
    return (n_pass / len(measured)) * 100

def flag_testers(per_tester, max_gap):
    """Return testers whose yield is more than max_gap points below the median."""
    median = per_tester.median()

    # TODO D: keep only the testers whose yield is below (median - max_gap)
    flagged = per_tester[per_tester < (median - max_gap)]

    return list(flagged.index), median

def yield_by_tester(df):
    """Return yield % for each tester, using measured chips only."""
    measured = df[~df["voltage_missing"]]
    return measured.groupby("tester")["passed"].mean() * 100


def plot_voltage_hist(df, outpath, vmin, vmax):
    """Histogram of measured voltages per tester, with spec limits marked."""
    measured = df[~df["voltage_missing"]]
    plt.figure(figsize=(8, 5))
    for tester, group in measured.groupby("tester"):
        plt.hist(group["voltage"], bins=60, range=(3.10, 3.45), alpha=0.5, label=tester)

    # TODO B: draw the two red dashed lines at vmin and vmax (the parameters)
    plt.axvline(vmin, color='red', linestyle='--', label='Lower Spec Limit')
    plt.axvline(vmax, color='red', linestyle='--', label='Upper Spec Limit')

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
    measured["day"] = measured["timestamp"].dt.day
    daily = measured.groupby(["day", "tester"])["passed"].mean() * 100
    daily = daily.unstack("tester")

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
    per_tester = yield_by_tester(df)
    overall = compute_yield(df)

    plt.figure(figsize=(6, 5))
    bars = plt.bar(per_tester.index, per_tester.values)
    plt.bar_label(bars, fmt="%.1f%%")
    plt.axhline(overall, color="gray", linestyle="--", label=f"Overall: {overall:.1f}%")
    plt.ylim(0, 110)
    plt.yticks(range(0, 101, 20)) 
    plt.xlabel("Tester")
    plt.ylabel("Yield (%)")
    plt.title("Yield by tester")
    plt.legend(loc="lower right")
    plt.savefig(outpath, dpi=150)
    plt.close()
    print(f"Saved {outpath}")


def parse_args():
    """Read the options typed on the command line."""
    parser = argparse.ArgumentParser(description="Analyze a chip test log.")
    parser.add_argument("csvfile", help="path to the test log CSV")
    parser.add_argument("--vmin", type=float, default=3.25, help="lower spec limit (V)")

    # TODO C: add --vmax the same way, with default 3.35
    parser.add_argument("--vmax", type=float, default=3.35, help="upper spec limit (V)")
    parser.add_argument("--gap", type=float, default=5.0, help="flag testers this many points below the median")
    
    return parser.parse_args()


if __name__ == "__main__":
    os.makedirs("output", exist_ok=True)
    args = parse_args()

    df = load_data(args.csvfile)
    df = add_pass_fail(df, args.vmin, args.vmax)

    print(f"Spec: {args.vmin} V to {args.vmax} V")
    y = compute_yield(df)
    print(f"Yield (measured chips only): {y:.2f}%")

    per_tester = yield_by_tester(df)
    print("\nYield by tester:")
    print(per_tester.round(2))
    flagged, median = flag_testers(per_tester, args.gap)
    print(f"\nMedian tester yield: {median:.2f}%")
    if flagged:
        for t in flagged:
            gap = median - per_tester[t]
            print(f"FLAG: {t} is {gap:.1f} points below the median ({per_tester[t]:.2f}%)")
    else:
        print("No tester is clearly worse than the others.")

    plot_voltage_hist(df, "output/voltage_hist.png", args.vmin, args.vmax)
    plot_daily_yield(df, "output/daily_yield.png")
    plot_tester_yield(df, "output/tester_yield.png")