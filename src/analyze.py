import pandas as pd

DATAFILE = "data/test_log.csv"


def load_data(path):
    """Read the test log CSV and return a cleaned DataFrame."""
    df = pd.read_csv(path)

    # TODO 1: convert the timestamp column from text to real dates
    df["timestamp"] = pd.to_datetime(df["timestamp"])

    # TODO 2: count how many voltages are missing
    n_missing = df["voltage"].isna().sum()
    print(f"Missing voltages: {n_missing}")

    # TODO 3: add a True/False column called "voltage_missing"
    df["voltage_missing"] = df["voltage"].isna()

    return df


if __name__ == "__main__":
    df = load_data(DATAFILE)
    print(df.shape)
    print(df.dtypes)
    print(df.head())