"""Check saved real run outputs against challenge invariants. No Dapr dependency."""

import json
from pathlib import Path


def check(k, r):
    keys = {
        "1": dict(niceScore=92, wishes=["BIK", "CHM", "PUP"], giftCode="GIFT-BIK-0042"),
        "2": dict(built=5, itemCount=6, defective=["YOYO"], totalWeightGrams=5000),
        "3a": dict(score=50, giftBudget=0, decidedBy="operator", verdict="naughty"),
        "3b": dict(score=50, giftBudget=100, decidedBy="timeout", verdict="nice"),
        "4": dict(
            cyclesRun=4,
            alertCount=2,
            status="flight-ready",
            alerts=[
                dict(cycle=2, metric="heartRate", value=91),
                dict(cycle=3, metric="harnessTension", value=455),
            ],
        ),
        "5": dict(totalHouseholds=405, totalSleighLoads=10),
        "6": dict(
            totalAttempts=11,
            wornCount=3,
            worn=["T1", "T3", "T5"],
            replacement=dict(status="failed", reason="supplier closed"),
        ),
        "7": dict(
            status="compensated",
            failedStep="assign_pilot",
            compensationsRun=3,
            compensations=[
                "release_sleigh_bay",
                "release_wrapping_line",
                "release_stock",
            ],
        ),
        "8a": dict(stagesCompleted=4, status="launched"),
        "8b": dict(stagesCompleted=4, status="launched"),
        "9a": dict(totalLegs=7, version="v1"),
        "9b": dict(totalLegs=7, version="v2", airspace="clear"),
        "10": dict(totalItems=12, totalWeightGrams=10600),
        "11": dict(
            paintAttempts=4,
            carrier="polar-express",
            quality=dict(passed=True, checkedBy="southern-workshop"),
        ),
        "12": dict(
            totalSleighLoads=10, fuelKg=900, fueledBy="hangar", status="launched"
        ),
    }
    for key, v in keys[k].items():
        if r[key] != v:
            raise ValueError((k, key, r[key], v))
    if k == "11" and [t["paintedBy"] for t in r["toys"]] != ["southern-workshop"] * 3:
        raise ValueError(k)
    if k in ("12", "5") and [d["sleighLoads"] for d in r["districts"]] != [3, 2, 5]:
        raise ValueError(k)


if __name__ == "__main__":
    runs = sorted(Path(".").glob("challenge-*/run-*.json"))
    for path in runs:
        obj = json.loads(path.read_text())
        check(path.stem[4:], obj["output"])
    if len(runs) != 15:
        raise ValueError("expected 15 runs")
    print("15 saved runs verified")
