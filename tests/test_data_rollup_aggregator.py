import json

from data_rollup_aggregator import bucket_start, rollup
from data_rollup_aggregator.cli import main

EVENTS = [
    {"ts": 0, "value": 10, "user": "a", "region": "eu"},
    {"ts": 30, "value": 20, "user": "b", "region": "eu"},
    {"ts": 65, "value": 5, "user": "a", "region": "us"},
    {"ts": 119, "value": 15, "user": "c", "region": "us"},
]


def test_buckets():
    assert bucket_start(119, 60) == 60
    report = rollup(EVENTS, bucket_seconds=60, group_field="region")
    rows = {(r["bucket_start"], r["group"]): r for r in report["rows"]}
    assert rows[(0, "eu")]["sum"] == 30
    assert rows[(60, "us")]["mean"] == 10.0
    assert rows[(0, "eu")]["distinct"] == 2


def test_cli(tmp_path, capsys):
    events = tmp_path / "e.jsonl"
    events.write_text("\n".join(json.dumps(e) for e in EVENTS))
    assert main([str(events), "--bucket-seconds", "60", "--format", "json"]) == 0
    assert '"count": 2' in capsys.readouterr().out
