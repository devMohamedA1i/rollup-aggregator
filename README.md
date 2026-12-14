# data-rollup-aggregator

Downsamples high-frequency event streams into epoch-aligned 1m/1h/1d rollups with count/sum/mean/min/max, exact distinct counts, and top-category sketches. Written in Python for data pipelines, data quality, and analytics, it runs locally and its test suite is fully testable offline.

## Problem

Raw event firehoses are too granular for dashboards. This aggregator buckets by epoch-aligned windows (optionally per group) and summarizes each bucket in one pass.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Minute rollups grouped by region:

```bash
data-rollup-aggregator events.jsonl --bucket-seconds 60 --group-by region
```

3. Hourly rollups as JSON:

```bash
data-rollup-aggregator events.jsonl --bucket-seconds 3600 --format json
```

## Architecture

Buckets align to `floor(ts / size) * size`. Each row carries count, sum, mean, min/max over numeric values, distinct count over the `user` field, and top categories from the `category` field.

## Usage

```python
from data_rollup_aggregator import rollup

report = rollup(events, bucket_seconds=3600)
print(report["rows"][0])
```

CLI flags: positional `events` (or `-`), `--bucket-seconds`, `--value`, `--group-by`, `--ts`, and `--format {text,json}`.

## License

Apache-2.0. See [LICENSE](LICENSE).
