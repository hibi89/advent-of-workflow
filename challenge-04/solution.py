from common import timedelta


def read_telemetry(ctx, x):
    readings = {
        "Comet": [(62, 310, False), (91, 320, False), (70, 455, False), (66, 300, True)]
    }
    return dict(
        zip(
            ["heartRate", "harnessTension", "flightReady"],
            readings[x["reindeer"]][x["cycle"] - 1],
        )
    )


def Monitor(ctx, x):
    row = yield ctx.call_activity(read_telemetry, input=x)
    alerts = list(x["alerts"])
    for metric, limit in [("heartRate", 85), ("harnessTension", 400)]:
        if row[metric] > limit:
            alerts.append(dict(cycle=x["cycle"], metric=metric, value=row[metric]))
    if row["flightReady"] or x["cycle"] >= x["cycleBudget"]:
        return dict(
            cyclesRun=x["cycle"],
            alerts=alerts,
            alertCount=len(alerts),
            status="flight-ready" if row["flightReady"] else "budget-exhausted",
        )
    yield ctx.create_timer(timedelta(seconds=3))
    ctx.continue_as_new(dict(x, cycle=x["cycle"] + 1, alerts=alerts))


workflows = [Monitor]
activities = [read_telemetry]
