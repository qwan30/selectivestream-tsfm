"""Inspect immutable BizITObs sources without reading or scoring forecast errors."""
import bisect
import csv
import hashlib
import io
import json
import re
from collections import Counter
from datetime import datetime
from urllib.parse import quote
from urllib.request import urlopen

REVISION = "fec39821ee492aa4874e562d03695ce2e64a39a1"
BASE = f"https://raw.githubusercontent.com/BizITObs/BizITObservabilityData/{REVISION}/"
FILES = {
    "application": ("Complete/Time Series/RobotShop/Application.csv",
                    "eb7599a1b7283cb8872e72a901cec5e77b1bf3602b1e8d2d5b5c3ae236269aa4"),
    "service": ("Complete/Time Series/RobotShop/Service.csv",
                "ba8cc50a98567dd1ec455f73f3a472ddfbd0950585b7909ceaa1afc41d2cddd9"),
    "bpi2012": ("Complete/Event Logs/BPI2012(A+O).csv",
                "d2649a87a9ba7d1c14cc8d2659af6e6ea8d8f30513e447d0569a5964271376de"),
    "l2c": ("Complete/Event Logs/L2C.csv",
            "2364cb39b2a1d4bfd6d0c90dbce09ecb04ca04fefb8d5286b59ce2b70cb6913c"),
    "readme": ("Complete/README.md", "4144e1725b4d7ca4f3411731abc43d57661cc6070d767e641bb340dbd71d82e3"),
    "license": ("LICENSE", "712bb0b40cdb4432704982b8759f2a51de6c3d6767a697abda52ce1cec665f37"),
}
METRIC = re.compile(r"^(.+):(?:calls\.sum|erroneousCalls\.sum|latency\.(?:sum|mean))$")
ALERT = "Abnormal termination"


def read_verified(name):
    path, expected = FILES[name]
    with urlopen(BASE + quote(path), timeout=60) as response:
        payload = response.read()
    actual = hashlib.sha256(payload).hexdigest()
    if actual != expected:
        raise ValueError(f"SHA-256 mismatch for {path}: {actual}")
    return payload.decode("utf-8-sig")


def csv_reader(data):
    return csv.DictReader(io.StringIO(data, newline=""))


def inspect_robotshop(data, target, path, identity):
    reader = csv_reader(data)
    metrics = [k for k in reader.fieldnames if METRIC.fullmatch(k)]
    alert_fields = [k for k in reader.fieldnames if k not in {"timestamp", *metrics}]
    rows = list(reader)
    timestamps = [datetime.fromisoformat(r["timestamp"]) for r in rows]
    target_index = [i for i, row in enumerate(rows) if row[target] != ""]
    active = Counter()
    positive = set()
    nonbinary = set()
    samples = []
    for i, row in enumerate(rows):
        triggered = [key for key in alert_fields if row[key] and float(row[key]) != 0]
        active[len(triggered)] += 1
        positive.update(triggered)
        nonbinary.update(key for key in triggered if float(row[key]) != 1)
        if not row[ALERT] or float(row[ALERT]) == 0 or len(samples) >= 3:
            continue
        next_candidate = bisect.bisect_right(target_index, i)
        next_index = target_index[next_candidate] if next_candidate < len(target_index) else None
        samples.append({
            "source": path,
            "csv_row": i + 2,
            "exported_bucket_time": row["timestamp"],
            "exported_alert_channel": ALERT,
            "kpi_series": target,
            "kpi_object_name": identity,
            "alert_service_id": None,
            "deployment_id": None,
            "event_id": None,
            "actual_receipt_time": None,
            "next_exported_kpi_row": next_index + 2 if next_index is not None else None,
            "next_exported_kpi_time": rows[next_index]["timestamp"] if next_index is not None else None,
            "workload_label": None,
            "workload_label_source": None,
        })
    stats = {
        "rows": len(rows),
        "columns": len(reader.fieldnames),
        "kpi_columns": len(metrics),
        "alert_channels": len(alert_fields),
        "alert_channels_with_nonzero": len(positive),
        "alert_channels_with_values_outside_0_1": len(nonbinary),
        "nonzero_alert_cells": sum(count * frequency for count, frequency in active.items()),
        "buckets_with_nonzero_alerts": len(rows) - active[0],
        "alert_cells_missing": sum(row[key] == "" for row in rows for key in alert_fields),
        "distinct_kpi_entity_names": len({METRIC.fullmatch(k)[1] for k in metrics}),
        "target_kpi_available_rows": len(target_index),
        "target_kpi_missing_rows": len(rows) - len(target_index),
        "strictly_increasing_unique_timestamps": all(a < b for a, b in zip(timestamps, timestamps[1:])),
        "first_bucket": rows[0]["timestamp"],
        "last_bucket": rows[-1]["timestamp"],
        "buckets_with_unavailable_required_fields": dict.fromkeys(
            ["event_id", "alert_service_id", "deployment_id", "return_cue_receipt_time", "independent_workload_label"],
            len(rows) - active[0],
        ),
        "eligible_return_events": 0,
    }
    return stats, samples, timestamps


def inspect_business_log(data, case_key, activity_key, timestamp_key):
    reader = csv_reader(data)
    rows = list(reader)
    timestamps = [r[timestamp_key] for r in rows if r[timestamp_key]]
    return {
        "rows": len(rows),
        "columns": len(reader.fieldnames),
        "distinct_nonempty_business_case_ids": len({r[case_key] for r in rows if r[case_key]}),
        "distinct_nonempty_activity_names": len({r[activity_key] for r in rows if r[activity_key]}),
        "missing_business_case_id": sum(not r[case_key] for r in rows),
        "missing_activity_name": sum(not r[activity_key] for r in rows),
        "missing_business_event_timestamp": len(rows) - len(timestamps),
        "first_business_event_timestamp": min(timestamps),
        "last_business_event_timestamp": max(timestamps),
        "rows_with_robotshop_deployment_join_key": 0,
        "eligible_return_events": 0,
    }


def main():
    raw = {name: read_verified(name) for name in FILES}
    application, app_samples, app_times = inspect_robotshop(
        raw["application"], "Robot-Shop:calls.sum", FILES["application"][0], "Robot-Shop")
    service, service_samples, service_times = inspect_robotshop(
        raw["service"], "robot-shop:calls.sum", FILES["service"][0], "robot-shop")
    report = {
        "revision": REVISION,
        "sources": {name: {"url": BASE + quote(path), "sha256": expected}
                    for name, (path, expected) in FILES.items()},
        "data_license": raw["license"].splitlines()[0],
        "robotshop": {
            "application": application,
            "service": service,
            "common_timestamps": len(set(app_times).intersection(service_times)),
            "deployment_series_described": 1,
            "independently_identifiable_eligible_deployments": 0,
        },
        "event_logs": {
            "bpi2012": inspect_business_log(raw["bpi2012"], "case:concept:name", "concept:name", "time:timestamp"),
            "l2c": inspect_business_log(raw["l2c"], "unify_id", "activity", "event_time"),
        },
        "sample_rows": app_samples + service_samples,
        "verdict": "metadata_insufficient",
    }
    print(json.dumps(report, indent=2, ensure_ascii=True))


if __name__ == "__main__":
    main()

