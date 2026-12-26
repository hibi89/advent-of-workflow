from common import w, retry
import os


def seal(ctx, d):
    return dict(
        d, sleighLoads=(d["households"] + 49) // 50, manifestId="MAN-" + d["district"]
    )


def Manifest(ctx, d):
    return (yield ctx.call_activity(seal, input=d))


def fuel_sleigh(ctx, n):
    return dict(fuelKg=90 * n, fueledBy=os.environ["APP_ID"])


def ChristmasEve(ctx, x):
    rows = yield w.when_all(
        [ctx.call_child_workflow(Manifest, input=d) for d in x["districts"]]
    )
    total = sum(r["sleighLoads"] for r in rows)
    fuel = yield ctx.call_activity(
        "fuel_sleigh", app_id="hangar", input=total, retry_policy=retry()
    )
    ctx.set_custom_status("ready for release")
    decision = yield ctx.wait_for_external_event("go-no-go")
    return dict(
        fuel,
        districts=rows,
        totalSleighLoads=total,
        status="launched" if decision["decision"] == "go" else "scrubbed",
    )


workflows = [ChristmasEve, Manifest]
activities = [seal]
remote = [fuel_sleigh]
