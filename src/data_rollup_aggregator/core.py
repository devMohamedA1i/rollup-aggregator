"""Time-bucket rollups with sketch-style summaries."""

from __future__ import annotations

from collections import Counter


def bucket_start(ts, size_seconds):
    ts = float(ts)
    return int(ts // size_seconds * size_seconds)


def rollup(
    events, bucket_seconds=60, value_field="value", group_field=None, ts_field="ts", top_k=3
):
    buckets = {}
    for event in events or []:
        start = bucket_start(event.get(ts_field, 0), bucket_seconds)
        group = str(event.get(group_field, "")) if group_field else ""
        key = (start, group)
        entry = buckets.setdefault(
            key,
            {
                "bucket_start": start,
                "group": group,
                "count": 0,
                "sum": 0.0,
                "min": None,
                "max": None,
                "values": [],
                "distinct": set(),
                "categories": Counter(),
            },
        )
        value = event.get(value_field)
        entry["count"] += 1
        if isinstance(value, (int, float)):
            entry["sum"] += float(value)
            entry["values"].append(float(value))
            entry["min"] = value if entry["min"] is None else min(entry["min"], value)
            entry["max"] = value if entry["max"] is None else max(entry["max"], value)
        entry["distinct"].add(repr(event.get("distinct_field", event.get("user", ""))))
        entry["categories"][repr(event.get("category", ""))] += 1
    rows = []
    for key in sorted(buckets):
        entry = buckets[key]
        values = entry.pop("values")
        rows.append(
            {
                "bucket_start": entry["bucket_start"],
                "group": entry["group"],
                "count": entry["count"],
                "sum": round(entry["sum"], 6),
                "mean": round(entry["sum"] / len(values), 6) if values else None,
                "min": entry["min"],
                "max": entry["max"],
                "distinct": len(entry["distinct"]),
                "top_categories": entry["categories"].most_common(top_k),
            }
        )
    return {"bucket_seconds": bucket_seconds, "rows": rows}
