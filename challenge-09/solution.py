from common import attempt, retry


def plan_region(ctx, x):
    return dict(region=x, legs={"north": 4, "east": 3, "south": 5, "west": 2}[x])


def check_airspace(ctx, x):
    if attempt(x, "airspace") == 1:
        raise RuntimeError("retry airspace")
    return "clear"


def RouteV1(ctx, x):
    yield ctx.wait_for_external_event("dispatch")
    rows = []
    for region in x["regions"]:
        rows.append((yield ctx.call_activity(plan_region, input=region)))
    return dict(version="v1", regions=rows, totalLegs=sum(a["legs"] for a in rows))


def Region(ctx, x):
    return (yield ctx.call_activity(plan_region, input=x))


def RouteV2(ctx, x):
    yield ctx.wait_for_external_event("dispatch")
    rows = []
    for region in x["regions"]:
        rows.append((yield ctx.call_child_workflow(Region, input=region)))
    check = yield ctx.call_activity(
        check_airspace, input=ctx.instance_id, retry_policy=retry()
    )
    return dict(
        version="v2",
        regions=rows,
        totalLegs=sum(a["legs"] for a in rows),
        airspace=check,
    )


workflows = [RouteV1, RouteV2, Region]
activities = [plan_region, check_airspace]
