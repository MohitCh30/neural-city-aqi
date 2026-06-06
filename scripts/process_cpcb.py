import csv
import json
from collections import defaultdict
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
INPUT_PATH = ROOT / "3b01bcb8-0b14-4abf-b6f2-c1bfd384ba69.csv"
OUTPUT_PATH = ROOT / "src" / "data" / "cpcb-processed.json"


def main() -> None:
    pollutant_totals = defaultdict(lambda: defaultdict(float))
    pollutant_counts = defaultdict(lambda: defaultdict(int))
    city_states = {}

    with INPUT_PATH.open("r", encoding="utf-8-sig", newline="") as csv_file:
        for row in csv.DictReader(csv_file):
            city = row["city"].strip()
            state = row["state"].strip()
            pollutant = row["pollutant_id"].strip()
            raw_average = row["pollutant_avg"].strip()

            if city:
                city_states.setdefault(city, state)

            if not city or not pollutant or not raw_average or raw_average.upper() == "NA":
                continue

            try:
                average = float(raw_average)
            except ValueError:
                continue

            pollutant_totals[city][pollutant] += average
            pollutant_counts[city][pollutant] += 1

    processed = []
    for city, state in city_states.items():
        pollutants = {
            pollutant: round(total / pollutant_counts[city][pollutant], 1)
            for pollutant, total in pollutant_totals[city].items()
        }
        processed.append(
            {
                "city": city,
                "state": state,
                "pollutants": dict(sorted(pollutants.items())),
            }
        )

    processed.sort(
        key=lambda item: (
            item["pollutants"].get("PM2.5") is not None,
            item["pollutants"].get("PM2.5", float("-inf")),
            item["city"],
        ),
        reverse=True,
    )

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as output_file:
        json.dump(processed, output_file, ensure_ascii=True, indent=2)
        output_file.write("\n")

    print(f"Wrote {len(processed)} cities to {OUTPUT_PATH.relative_to(ROOT)}")
    print("Top cities by PM2.5:")
    for item in [city for city in processed if "PM2.5" in city["pollutants"]][:10]:
        print(f"  {item['city']}: {item['pollutants']['PM2.5']}")


if __name__ == "__main__":
    main()
