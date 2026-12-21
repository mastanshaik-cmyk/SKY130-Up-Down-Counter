# SPDX-License-Identifier: Apache-2.0
"""Check final LibreLane timing metrics for this project's nine SKY130 corners."""

import argparse
import csv
import math
from pathlib import Path

CORNERS = tuple(
    f"{rc}_{pvt}"
    for rc in ("nom", "min", "max")
    for pvt in ("tt_025C_1v80", "ss_100C_1v60", "ff_n40C_1v95")
)
SLACK = ("timing__setup__ws", "timing__hold__ws")
COUNTS = (
    "timing__setup_vio__count",
    "timing__hold_vio__count",
    "design__max_slew_violation__count",
    "design__max_cap_violation__count",
    "design__max_fanout_violation__count",
)


def read_metrics(path):
    """Keep the original keys so that a failure points to the exact CSV row."""
    values = {}
    with path.open(newline="", encoding="utf-8-sig") as stream:
        for row in csv.reader(stream):
            if not row or row[0].split("__corner:")[0] not in SLACK + COUNTS:
                continue
            if len(row) != 2 or row[0] in values:
                raise ValueError(f"Malformed or duplicate metric in {path}: {row}")
            values[row[0]] = row[1]
    return values


def failures(metrics):
    """Require the totals and each corner separately, even when the totals pass."""
    corners = set(CORNERS)
    corners.update(k.split("__corner:", 1)[1] for k in metrics if "__corner:" in k)
    for suffix in [""] + [f"__corner:{c}" for c in sorted(corners)]:
        for name in SLACK + COUNTS:
            key = name + suffix
            if key not in metrics:
                yield f"Missing {key}"
                continue
            try:
                value = float(metrics[key])
            except (TypeError, ValueError):
                yield f"Invalid {key} = {metrics[key]!r}"
                continue
            if not math.isfinite(value) or (value < 0 if name in SLACK else value != 0):
                yield f"{key} = {value:g}"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("metrics", type=Path, help="Path to stats/metrics.csv")
    args = parser.parse_args()
    values = read_metrics(args.metrics)
    errors = list(failures(values))
    if errors:
        raise SystemExit("Timing check failed\n" + "\n".join(errors))
    print(f"Timing check passed for all {len(CORNERS)} required SKY130 corners")
    for name in SLACK:
        print(f"{name} = {float(values[name]):.6f} ns")


if __name__ == "__main__":
    main()
