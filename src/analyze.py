import pandas as pd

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


if __name__ == "__main__":
    df = load_data(DATAFILE)
    df = add_pass_fail(df)
    y = compute_yield(df)
    print(f"Yield (measured chips only): {y:.2f}%")