import argparse
import csv

RATES = (0.03, 0.07, 0.10)


def simulate(principal, years, rates=RATES):
    rows = []
    for year in range(1, years + 1):
        rows.append([year] + [round(principal * (1 + rate) ** year, 2) for rate in rates])
    return rows


def main():
    parser = argparse.ArgumentParser(description="Simulate compound interest.")
    parser.add_argument("-p", "--principal", type=float, default=1000.0,
                        help="starting principal (default: 1000)")
    parser.add_argument("-y", "--years", type=int, default=10,
                        help="number of years to simulate (default: 10)")
    parser.add_argument("-o", "--output", default="compound_interest.csv",
                        help="output CSV file (default: compound_interest.csv)")
    args = parser.parse_args()

    rows = simulate(args.principal, args.years)
    header = ["year"] + [f"rate_{int(rate * 100)}pct" for rate in RATES]

    with open(args.output, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(header)
        writer.writerows(rows)

    print(f"Wrote {len(rows)} rows to {args.output}")


if __name__ == "__main__":
    main()
