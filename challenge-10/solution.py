from common import weights, attempt, retry, w
import time, threading

lock = threading.Lock()
active = 0


def assemble(ctx, x):
    global active
    with lock:
        active += 1
        print("assembly slots in use", active, flush=True)
    try:
        toy = x["toy"]
        time.sleep(0.35)
        if toy == "ROBOT" and attempt(x["instance"], toy) == 1:
            raise RuntimeError("calibration")
        return dict(toy=toy, weightGrams=weights[toy])
    finally:
        with lock:
            active -= 1


def Crate(ctx, x):
    items = yield w.when_all(
        [
            ctx.call_activity(
                assemble,
                input=dict(instance=ctx.instance_id, toy=t),
                retry_policy=retry(),
            )
            for t in x["toys"]
        ]
    )
    return dict(
        crateId=x["crateId"],
        itemCount=len(items),
        totalWeightGrams=sum(i["weightGrams"] for i in items),
    )


def Power(ctx, x):
    rows = yield w.when_all(
        [ctx.call_child_workflow(Crate, input=c) for c in x["crates"]]
    )
    return dict(
        crates=rows,
        totalItems=sum(r["itemCount"] for r in rows),
        totalWeightGrams=sum(r["totalWeightGrams"] for r in rows),
    )


workflows = [Power, Crate]
activities = [assemble]
