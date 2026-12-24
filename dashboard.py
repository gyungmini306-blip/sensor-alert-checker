import csv
import math
from html import escape
from pathlib import Path

THRESHOLD = 58.0
BAR_BASE = 45.0
CHART_MIN = 45.0
LOG_FILE = Path(__file__).with_name("sensor_log.csv")
REPORT_FILE = Path(__file__).with_name("report.html")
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
    avg_temp = sum(float(r["온도"]) for r in records) / count if count else 0.0
    max_record = max(records, key=lambda r: float(r["온도"])) if count else {"시간": "-", "온도": 0.0}
    exceeded_count = sum(1 for r in records if float(r["온도"]) > THRESHOLD)
    return {
        "count": count,
        "avg_temp": avg_temp,
        "max_temp": float(max_record["온도"]),
        "max_time": str(max_record["시간"]),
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


def build_report_html(
    records: list[dict[str, float | str]],
    summary: dict[str, float | int | str],
) -> str:
    max_temp = float(summary["max_temp"])
    chart_max = max(62.0, float(math.ceil(max_temp + 2.0)))
    chart_span = chart_max - CHART_MIN
    chart_height = 240

    threshold_bottom_px = round(((THRESHOLD - CHART_MIN) / chart_span) * chart_height)

    tick_values = []
    tick = int(CHART_MIN)
    while tick <= int(chart_max):
        tick_values.append(float(tick))
        tick += 5
    if tick_values[-1] != chart_max:
        tick_values.append(chart_max)

    grid_lines_html = []
    for val in tick_values:
        bottom_px = round(((val - CHART_MIN) / chart_span) * chart_height)
        grid_lines_html.append(
            f'<div class="grid-line" style="bottom:{bottom_px}px;"><span>{val:.0f}°C</span></div>'
        )

    bars_html = []
    labels_html = []
    for record in records:
        temp = float(record["온도"])
        time_label = escape(str(record["시간"]))
        is_alert = temp > THRESHOLD
        clamped = max(CHART_MIN, temp)
        height_px = max(6, round(((clamped - CHART_MIN) / chart_span) * chart_height))
        bar_class = "bar alert" if is_alert else "bar normal"
        val_class = "bar-value alert-text" if is_alert else "bar-value"
        bars_html.append(
            f"""
            <div class="bar-col">
              <div class="{bar_class}" style="height:{height_px}px;">
                <span class="{val_class}">{temp:.1f}°C</span>
              </div>
            </div>
            """
        )
        labels_html.append(f'<div class="bar-time">{time_label}</div>')

    rows_html = []
    for record in records:
        temp = float(record["온도"])
        time_label = escape(str(record["시간"]))
        is_alert = temp > THRESHOLD
        badge = '<span class="badge alert">경보</span>' if is_alert else '<span class="badge normal">정상</span>'
        row_class = ' class="alert-row"' if is_alert else ""
        rows_html.append(
            f"<tr{row_class}><td>{time_label}</td><td>{temp:.1f}°C</td><td>{badge}</td></tr>"
        )

    return f"""<!DOCTYPE html>
<html lang="ko">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{escape(DASHBOARD_TITLE)}</title>
  <style>
    :root {{
      --primary: #1d4ed8;
      --primary-soft: #eff6ff;
      --primary-bar: #2563eb;
      --alert: #dc2626;
      --alert-soft: #fef2f2;
      --ink: #0f172a;
      --sub: #475569;
      --line: #e2e8f0;
      --bg: #f1f5f9;
      --card: #ffffff;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      padding: 28px 20px;
      background: var(--bg);
      color: var(--ink);
      font-family: "Malgun Gothic", "Apple SD Gothic Neo", "Noto Sans KR", sans-serif;
    }}
    .wrap {{
      max-width: 920px;
      margin: 0 auto;
    }}
    header {{
      background: linear-gradient(135deg, #1e3a8a, #2563eb);
      color: #ffffff;
      border-radius: 16px;
      padding: 22px 26px;
      margin-bottom: 18px;
      display: flex;
      justify-content: space-between;
      align-items: center;
      flex-wrap: wrap;
      gap: 10px;
    }}
    header h1 {{
      margin: 0;
      font-size: 26px;
      letter-spacing: -0.02em;
    }}
    header p {{
      margin: 4px 0 0;
      font-size: 14px;
      opacity: 0.9;
    }}
    .pill {{
      background: rgba(255, 255, 255, 0.18);
      border: 1px solid rgba(255, 255, 255, 0.3);
      padding: 6px 14px;
      border-radius: 999px;
      font-size: 14px;
      font-weight: 700;
    }}
    .cards {{
      display: grid;
      grid-template-columns: repeat(4, 1fr);
      gap: 14px;
      margin-bottom: 18px;
    }}
    .card {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 16px 18px;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }}
    .card .label {{
      font-size: 13px;
      color: var(--sub);
      margin-bottom: 6px;
      font-weight: 600;
    }}
    .card .value {{
      font-size: 26px;
      font-weight: 800;
      color: var(--primary);
    }}
    .card .sub {{
      margin-top: 4px;
      font-size: 13px;
      color: var(--sub);
    }}
    .card.alert-card .value {{
      color: var(--alert);
    }}
    .panel {{
      background: var(--card);
      border: 1px solid var(--line);
      border-radius: 14px;
      padding: 20px 22px;
      margin-bottom: 18px;
      box-shadow: 0 2px 6px rgba(15, 23, 42, 0.04);
    }}
    .panel-head {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;
      flex-wrap: wrap;
      gap: 8px;
    }}
    .panel h2 {{
      margin: 0;
      font-size: 18px;
      color: var(--ink);
    }}
    .legend {{
      display: flex;
      gap: 14px;
      font-size: 13px;
      color: var(--sub);
    }}
    .legend span {{
      display: inline-flex;
      align-items: center;
      gap: 6px;
    }}
    .dot {{
      width: 10px;
      height: 10px;
      border-radius: 3px;
      display: inline-block;
    }}
    .dot.normal {{ background: var(--primary-bar); }}
    .dot.alert {{ background: var(--alert); }}
    .chart-shell {{
      position: relative;
      padding: 28px 16px 0 54px;
    }}
    .chart-plot {{
      position: relative;
      height: {chart_height}px;
      border-left: 2px solid #cbd5e1;
      border-bottom: 2px solid #cbd5e1;
    }}
    .grid-line {{
      position: absolute;
      left: 0;
      right: 0;
      border-top: 1px dashed #e2e8f0;
      pointer-events: none;
    }}
    .grid-line span {{
      position: absolute;
      left: -48px;
      top: -9px;
      width: 40px;
      text-align: right;
      font-size: 12px;
      color: var(--sub);
      font-weight: 600;
    }}
    .threshold-line {{
      position: absolute;
      left: 0;
      right: 0;
      border-top: 2px dashed var(--alert);
      z-index: 3;
      pointer-events: none;
    }}
    .threshold-tag {{
      position: absolute;
      right: 6px;
      top: -24px;
      background: #fee2e2;
      color: var(--alert);
      border: 1px solid #fecaca;
      border-radius: 6px;
      padding: 1px 8px;
      font-size: 12px;
      font-weight: 700;
    }}
    .chart {{
      position: relative;
      z-index: 2;
      display: flex;
      align-items: flex-end;
      justify-content: space-around;
      gap: 12px;
      padding: 0 12px;
      height: {chart_height}px;
    }}
    .bar-col {{
      flex: 1;
      display: flex;
      justify-content: center;
      align-items: flex-end;
      height: 100%;
      min-width: 56px;
    }}
    .bar {{
      position: relative;
      width: 100%;
      max-width: 54px;
      border-radius: 7px 7px 0 0;
    }}
    .bar-value {{
      position: absolute;
      left: 50%;
      bottom: calc(100% + 5px);
      transform: translateX(-50%);
      font-size: 12px;
      font-weight: 700;
      color: var(--sub);
      white-space: nowrap;
    }}
    .bar-value.alert-text {{
      color: var(--alert);
    }}
    .bar.normal {{ background: linear-gradient(180deg, #3b82f6, #1d4ed8); }}
    .bar.alert {{ background: linear-gradient(180deg, #ef4444, #b91c1c); }}
    .x-labels {{
      display: flex;
      justify-content: space-around;
      gap: 12px;
      padding: 8px 12px 0;
    }}
    .bar-time {{
      flex: 1;
      text-align: center;
      font-size: 13px;
      font-weight: 600;
      color: var(--ink);
      min-width: 56px;
    }}
    .chart-note {{
      margin-top: 10px;
      font-size: 12px;
      color: var(--sub);
      text-align: right;
    }}
    table {{
      width: 100%;
      border-collapse: collapse;
      font-size: 14px;
    }}
    th, td {{
      padding: 10px 14px;
      text-align: left;
      border-bottom: 1px solid var(--line);
    }}
    th {{
      background: var(--primary-soft);
      color: var(--primary);
      font-weight: 700;
    }}
    tr.alert-row {{
      background: var(--alert-soft);
    }}
    .badge {{
      display: inline-block;
      padding: 3px 10px;
      border-radius: 999px;
      font-size: 12px;
      font-weight: 700;
    }}
    .badge.normal {{
      background: #dbeafe;
      color: #1d4ed8;
    }}
    .badge.alert {{
      background: #fee2e2;
      color: #dc2626;
    }}
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>{escape(DASHBOARD_TITLE)}</h1>
        <p>센서 온도 기록 실시간 요약 및 경보 현황</p>
      </div>
      <div class="pill">경보 기준값: {THRESHOLD:.1f}°C 초과</div>
    </header>

    <section class="cards">
      <div class="card">
        <div class="label">기록 수</div>
        <div class="value">{summary['count']}건</div>
        <div class="sub">sensor_log.csv 기준</div>
      </div>
      <div class="card">
        <div class="label">평균 온도</div>
        <div class="value">{summary['avg_temp']:.1f}°C</div>
        <div class="sub">전체 측정 평균</div>
      </div>
      <div class="card">
        <div class="label">가장 높은 온도</div>
        <div class="value">{summary['max_temp']:.1f}°C</div>
        <div class="sub">측정 시각 {escape(str(summary['max_time']))}</div>
      </div>
      <div class="card alert-card">
        <div class="label">경보 수</div>
        <div class="value">{summary['exceeded_count']}회</div>
        <div class="sub">{THRESHOLD:.1f}°C 초과 기록</div>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2>시간별 온도 막대 그래프</h2>
        <div class="legend">
          <span><i class="dot normal"></i>정상 (58.0°C 이하)</span>
          <span><i class="dot alert"></i>경보 (58.0°C 초과)</span>
        </div>
      </div>
      <div class="chart-shell">
        <div class="chart-plot">
          {"".join(grid_lines_html)}
          <div class="threshold-line" style="bottom:{threshold_bottom_px}px;">
            <span class="threshold-tag">기준선 {THRESHOLD:.1f}°C</span>
          </div>
          <div class="chart">
            {"".join(bars_html)}
          </div>
        </div>
        <div class="x-labels">
          {"".join(labels_html)}
        </div>
        <div class="chart-note">Y축 기준: {CHART_MIN:.0f}°C ~ {chart_max:.0f}°C (45°C 바닥 기준)</div>
      </div>
    </section>

    <section class="panel">
      <div class="panel-head">
        <h2>전체 온도 기록표</h2>
      </div>
      <table>
        <thead>
          <tr>
            <th>시간</th>
            <th>온도</th>
            <th>상태</th>
          </tr>
        </thead>
        <tbody>
          {"".join(rows_html)}
        </tbody>
      </table>
    </section>
  </div>
</body>
</html>
"""


def write_report(
    records: list[dict[str, float | str]],
    summary: dict[str, float | int | str],
    output_path: Path,
) -> None:
    html_content = build_report_html(records, summary)
    output_path.write_text(html_content, encoding="utf-8")


def main() -> None:
    records = load_records(LOG_FILE)
    summary = summarize(records)
    print_summary(summary)
    print_status_board(records)
    write_report(records, summary, REPORT_FILE)


if __name__ == "__main__":
    main()
