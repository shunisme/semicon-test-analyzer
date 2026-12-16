import csv
import os
import random
from datetime import datetime, timedelta

N_UNITS = 10_000
START = datetime(2027, 1, 1)
TESTERS = ["T1", "T2", "T3"]
OUTFILE = "data/test_log.csv"


def make_voltage(tester, minutes_since_start):
    """Return one voltage reading for this tester at this time."""
    # TODO 1: noise level. T3 -> 0.045, T1 and T2 -> 0.025
    if tester == "T3":
        sigma = 0.045
    else:
        sigma = 0.025

    mean = 3.30

    # TODO 2: drift for T2 after day 3
    if tester == "T2" and minutes_since_start > 4320:
        mean = mean + 0.000004 * (minutes_since_start - 4320)

    return round(random.gauss(mean, sigma), 4)


def main():
    os.makedirs("data", exist_ok=True)
    random.seed(42)
    with open(OUTFILE, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["timestamp", "unit_id", "tester", "voltage", "current_mA", "temp_C"])

        for i in range(N_UNITS):
            t = START + timedelta(minutes=i)
            tester = random.choice(TESTERS)
            v = make_voltage(tester, i)

            # TODO 3: 1% chance the voltage is blank
            if random.random() < 0.01:
                v = ""

            current = round(random.gauss(120, 5), 1)
            temp = round(random.gauss(45, 3), 1)

            # TODO 4: write this row to the file
            writer.writerow([t, f"U{i:05d}", tester, v, current, temp])

    print(f"Wrote {N_UNITS} rows to {OUTFILE}")


if __name__ == "__main__":
    main()
    