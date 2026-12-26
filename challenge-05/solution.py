from common import w


def load_roster(ctx, x):
    return x["households"]


def allocate_capacity(ctx, n):
    return (n + 49) // 50


def seal_manifest(ctx, x):
    return "MAN-" + x["district"]


def District(ctx, x):
    n = yield ctx.call_activity(load_roster, input=x)
    loads = yield ctx.call_activity(allocate_capacity, input=n)
    ref = yield ctx.call_activity(seal_manifest, input=dict(x, sleighLoads=loads))
    return dict(x, sleighLoads=loads, manifestId=ref)


def Relay(ctx, x):
    rows = yield w.when_all(
        [ctx.call_child_workflow(District, input=d) for d in x["districts"]]
    )
    return dict(
        planId=x["planId"],
        districts=rows,
        totalHouseholds=sum(d["households"] for d in rows),
        totalSleighLoads=sum(d["sleighLoads"] for d in rows),
    )


workflows = [Relay, District]
activities = [load_roster, allocate_capacity, seal_manifest]
