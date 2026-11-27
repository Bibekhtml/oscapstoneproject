"""Deterministic text, JSON, CSV, SVG, and HTML reporting."""

from __future__ import annotations

import csv
import html
import json
from pathlib import Path
from typing import Any


def _number(value: float) -> str:
    return f"{value:.2f}"


def format_trace(results: dict[str, Any]) -> str:
    lines = [f"OS RESOURCE LAB | {results['scenario_name']}", "=" * 68, "CPU SCHEDULING"]
    lines.append("Algorithm       Avg wait    Avg turnaround    Avg response    Gantt timeline")
    for result in results["scheduling"]:
        averages = result["averages"]
        timeline = " | ".join(f"{item['id']}[{item['start']}-{item['end']}]" for item in result["timeline"])
        lines.append(
            f"{result['algorithm']:<15} {_number(averages['waiting']):>8}"
            f" {_number(averages['turnaround']):>16} {_number(averages['response']):>15}    {timeline}"
        )
    lines.extend(["", "MEMORY PLACEMENT", "Strategy        Allocated    Failed    Internal fragmentation    Utilization"])
    for result in results["memory"]:
        lines.append(
            f"{result['strategy']:<15} {result['allocated']:>9} {result['failed']:>9}"
            f" {result['internal_fragmentation']:>25} {result['partition_utilization_percent']:>11.2f}%"
        )
    deadlock = results["deadlock"]
    lines.extend(["", "BANKER'S SAFETY CHECK"])
    lines.append(f"State: {'SAFE' if deadlock['safe'] else 'UNSAFE'}")
    lines.append(
        f"Safe sequence: {' -> '.join(deadlock['safe_sequence']) if deadlock['safe'] else 'none'}"
    )
    if deadlock["unfinished"]:
        lines.append(f"Unfinished processes: {', '.join(deadlock['unfinished'])}")
    lines.extend(["", "DISK SCHEDULING", "Algorithm    Total head movement    Average per request    Service order"])
    for result in results["storage"]:
        direction = f" ({result['direction']})" if result["direction"] else ""
        order = " -> ".join(str(position) for position in result["service_order"]) or "none"
        lines.append(
            f"{result['algorithm'] + direction:<14} {result['total_movement']:>20}"
            f" {result['average_movement_per_request']:>21.2f}    {order}"
        )
    return "\n".join(lines) + "\n"


def _comparison_svg(results: dict[str, Any]) -> str:
    width, height = 960, 440
    colors = ["#16697a", "#e07a5f", "#6a994e", "#d4a72c"]
    panels = [
        ("CPU average waiting time", [(item["algorithm"], item["averages"]["waiting"]) for item in results["scheduling"]], "time units"),
        ("Disk head movement", [(item["algorithm"], item["total_movement"]) for item in results["storage"]], "tracks"),
        ("Memory partition utilization", [(item["strategy"], item["partition_utilization_percent"]) for item in results["memory"]], "percent"),
    ]
    panel_width = 300
    svg = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" aria-labelledby="title desc">',
        '<title id="title">OS resource algorithm comparison</title>',
        '<desc id="desc">Bar charts compare CPU average waiting time, disk head movement, and memory partition utilization.</desc>',
        '<rect width="100%" height="100%" fill="#f5f2eb"/>',
        '<text x="34" y="42" font-family="Georgia,serif" font-size="24" fill="#172a3a">Algorithm comparison</text>',
    ]
    for panel_index, (title, items, unit) in enumerate(panels):
        left = 32 + panel_index * 310
        top = 88
        svg.append(f'<text x="{left}" y="{top}" font-family="Arial,sans-serif" font-size="15" font-weight="700" fill="#172a3a">{html.escape(title)}</text>')
        svg.append(f'<text x="{left}" y="{top + 19}" font-family="Arial,sans-serif" font-size="11" fill="#52616b">{html.escape(unit)}</text>')
        max_value = max((value for _, value in items), default=0) or 1
        bar_area = 210
        for index, (label, value) in enumerate(items):
            y = top + 50 + index * 52
            bar_width = max(1, (value / max_value) * bar_area)
            color = colors[index % len(colors)]
            svg.append(f'<text x="{left}" y="{y + 13}" font-family="Arial,sans-serif" font-size="11" fill="#172a3a">{html.escape(str(label))}</text>')
            svg.append(f'<rect x="{left}" y="{y + 19}" width="{bar_width:.1f}" height="18" rx="2" fill="{color}"/>')
            svg.append(f'<text x="{left + bar_width + 7:.1f}" y="{y + 33}" font-family="Arial,sans-serif" font-size="11" fill="#172a3a">{value:.2f}</text>')
        svg.append(f'<line x1="{left}" y1="{top + 50 + max(len(items), 1) * 52}" x2="{left + panel_width - 24}" y2="{top + 50 + max(len(items), 1) * 52}" stroke="#b8c2c4"/>')
    svg.append('</svg>')
    return "\n".join(svg)


def _html_report(results: dict[str, Any]) -> str:
    trace = html.escape(format_trace(results))
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>OS Resource Lab | {html.escape(results["scenario_name"])}</title>
<style>
:root{{--paper:#f5f2eb;--ink:#172a3a;--muted:#52616b;--teal:#16697a;--line:#d5d9d4;--coral:#e07a5f}}
*{{box-sizing:border-box}}body{{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 "Segoe UI",sans-serif}}
header{{background:#172a3a;color:#fff;padding:36px max(24px,calc((100vw - 1120px)/2)) 30px;border-bottom:5px solid var(--coral)}}
.eyebrow{{font-size:12px;letter-spacing:1.6px;text-transform:uppercase;color:#b9d8d8}}h1{{font:36px/1.1 Georgia,serif;margin:8px 0}}header p{{margin:0;color:#d4dfde}}
main{{max-width:1120px;margin:26px auto;padding:0 24px}}section{{padding:16px 0 24px;border-bottom:1px solid var(--line)}}h2{{font:24px Georgia,serif;margin:0 0 14px}}.grid{{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px}}.metric{{border-top:3px solid var(--teal);padding:12px 0}}.metric strong{{display:block;font:25px Georgia,serif}}.metric span{{color:var(--muted);font-size:13px}}
img{{display:block;width:100%;height:auto;margin:8px 0}}pre{{white-space:pre;overflow-x:auto;max-width:100%;background:#fff;padding:18px;border:1px solid var(--line);font:13px/1.55 ui-monospace,Consolas,monospace}}
footer{{max-width:1120px;margin:auto;padding:20px 24px;color:var(--muted);font-size:12px}}@media(max-width:700px){{header{{padding:26px 20px}}h1{{font-size:29px}}main{{padding:0 18px}}.grid{{grid-template-columns:1fr}}}}
</style></head><body>
<header><div class="eyebrow">Operating systems · capstone simulation</div><h1>OS Resource Lab</h1><p>Integrated resource-management analysis · {html.escape(results["scenario_name"])}</p></header>
<main><section><h2>Comparative view</h2><img src="comparison.svg" alt="Algorithm comparison charts"></section>
<section><h2>Run trace</h2><pre>{trace}</pre></section>
<section><h2>Reading the results</h2><div class="grid"><div class="metric"><strong>{len(results["scheduling"])}</strong><span>CPU scheduling policies compared</span></div><div class="metric"><strong>{len(results["memory"])}</strong><span>Memory placement strategies compared</span></div><div class="metric"><strong>{len(results["storage"])}</strong><span>Disk scheduling policies compared</span></div></div></section></main>
<footer>OS Resource Lab · Deterministic simulation output · No host resources are modified</footer></body></html>'''


def write_outputs(results: dict[str, Any], output_dir: str | Path) -> dict[str, Path]:
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    paths = {
        "trace": directory / "sample_run.txt",
        "json": directory / "results.json",
        "csv": directory / "comparison.csv",
        "chart": directory / "comparison.svg",
        "html": directory / "dashboard.html",
    }
    paths["trace"].write_text(format_trace(results), encoding="utf-8")
    paths["json"].write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
    with paths["csv"].open("w", encoding="utf-8", newline="") as output:
        writer = csv.writer(output)
        writer.writerow(["module", "algorithm", "metric", "value"])
        for item in results["scheduling"]:
            for metric, value in item["averages"].items():
                writer.writerow(["CPU scheduling", item["algorithm"], f"average_{metric}", f"{value:.2f}"])
        for item in results["memory"]:
            writer.writerow(["Memory", item["strategy"], "allocated_requests", item["allocated"]])
            writer.writerow(["Memory", item["strategy"], "internal_fragmentation", item["internal_fragmentation"]])
            writer.writerow(["Memory", item["strategy"], "partition_utilization_percent", item["partition_utilization_percent"]])
        for item in results["storage"]:
            writer.writerow(["Disk scheduling", item["algorithm"], "total_head_movement", item["total_movement"]])
    paths["chart"].write_text(_comparison_svg(results), encoding="utf-8")
    paths["html"].write_text(_html_report(results), encoding="utf-8")
    return paths