import argparse

from api import SalesRow, get_exporter


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("format", choices=["csv", "json"])
    args = parser.parse_args()
    rows = [SalesRow("Coffee, dark roast", 3), SalesRow("Tea", 5)]
    print(get_exporter(args.format).render(rows), end="\n" if args.format == "json" else "")
