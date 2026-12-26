from common import w, attempt, retry


class SupplierClosed(Exception):
    pass


def test_tube(ctx, x):
    count = attempt(x["instance"], x["tubeId"])
    if count <= x["failFirst"]:
        raise RuntimeError("flicker")
    return dict(tubeId=x["tubeId"], attempts=count)


def order_replacement(ctx, x):
    if x["supplier"] == "closed":
        raise SupplierClosed("supplier closed")
    return dict(status="ordered", tubes=x["worn"])


def VacuumBank(ctx, x):
    tasks = [
        ctx.call_activity(
            test_tube, input=dict(t, instance=ctx.instance_id), retry_policy=retry()
        )
        for t in x["tubes"]
    ]
    rows = yield w.when_all(tasks)
    worn = [t["tubeId"] for t in rows if t["attempts"] > 1]
    try:
        order = yield ctx.call_activity(
            order_replacement, input=dict(worn=worn, supplier=x["supplier"])
        )
    except w.TaskFailedError as exc:
        if "supplier closed" not in str(exc):
            raise
        order = dict(status="failed", reason="supplier closed")
    return dict(
        tubes=rows,
        totalAttempts=sum(t["attempts"] for t in rows),
        worn=worn,
        wornCount=len(worn),
        replacement=order,
    )


workflows = [VacuumBank]
activities = [test_tube, order_replacement]
