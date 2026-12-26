from common import w, attempt, retry, timedelta
import os


def paint(ctx, x):
    n = attempt(x["instance"], x["toy"])
    if x["toy"] == "KITE" and n == 1:
        raise RuntimeError("paint dry")
    return dict(
        toy=x["toy"], colour=x["colour"], paintedBy=os.environ["APP_ID"], attempts=n
    )


def quality_check(ctx, x):
    return dict(
        passed=all(t["colour"] == x["colour"] for t in x["items"]),
        checkedBy=os.environ["APP_ID"],
    )


def Shipment(ctx, x):
    dest = "southern-workshop"
    calls = [
        ctx.call_activity(
            "paint",
            app_id=dest,
            input=dict(instance=ctx.instance_id, toy=t, colour=x["colour"]),
            retry_policy=retry(),
        )
        for t in x["toys"]
    ]
    items = yield w.when_all(calls)
    event = ctx.wait_for_external_event("shipment-confirmed")
    timer = ctx.create_timer(timedelta(seconds=60))
    ctx.set_custom_status("awaiting carrier")
    winner = yield w.when_any([event, timer])
    carrier = event.get_result()["carrier"] if winner == event else "unconfirmed"
    qc = yield ctx.call_activity(
        "quality_check", app_id=dest, input=dict(items=items, colour=x["colour"])
    )
    return dict(
        toys=items,
        paintAttempts=sum(t["attempts"] for t in items),
        carrier=carrier,
        quality=qc,
    )


workflows = [Shipment]
activities = []
remote = [paint, quality_check]
