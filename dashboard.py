import csv
from pathlib import Path

THRESHOLD = 58.0
BAR_BASE = 45.0
LOG_FILE = Path(__file__).with_name("sensor_log.csv")
DASHBOARD_TITLE = "우리 공장 온도 관제판"


def load_records(csv_path: Path) -> list[dict[str, float | str]]:
    records = []
    with csv_path.open(newline="", encoding="utf-8") as file:
        reader = csv.DictReader(file)
        for row in reader:
            time_str = row["시간"].strip()
            temperature = float(row["온도"].strip())
            records.append({"시간": time_str, "온도": temperature})
    records.sort(key=lambda item: item["시간"])
    return records


def summarize(records: list[dict[str, float | str]]) -> dict[str, float | int | str]:
    count = len(records)
    avg_temp = sum(r["온도"] for r in records) / count if count else 0.0
    max_record = max(records, key=lambda r: r["온도"]) if count else {"시간": "-", "온도": 0.0}
    exceeded_count = sum(1 for r in records if r["온도"] > THRESHOLD)
    return {
        "count": count,
        "avg_temp": avg_temp,
        "max_temp": max_record["온도"],
        "max_time": max_record["시간"],
        "exceeded_count": exceeded_count,
    }


def print_summary(summary: dict[str, float | int | str]) -> None:
    print(f"=== {DASHBOARD_TITLE} ===")
    print(f"기록 수: {summary['count']}건")
    print(f"평균 온도: {summary['avg_temp']:.1f}도")
    print(f"가장 높은 온도: {summary['max_temp']:.1f}도 ({summary['max_time']})")
    print(f"기준값({int(THRESHOLD)}도) 초과 횟수: {summary['exceeded_count']}회")


def print_status_board(records: list[dict[str, float | str]]) -> None:
    print()
    print("[시간별 온도 상황판]")
    for record in records:
        temp = float(record["온도"])
        bar_count = max(0, int(temp - BAR_BASE))
        bar = "■" * bar_count
        alert = " 경보" if temp > THRESHOLD else ""
        print(f"{record['시간']} {temp:4.1f}도 {bar}{alert}")


def main() -> None:
    records = load_records(LOG_FILE)
    summary = summarize(records)
    print_summary(summary)
    print_status_board(records)


if __name__ == "__main__":
    main()
