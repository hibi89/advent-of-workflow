from common import weights, w


def manufacture(ctx, toy):
    return dict(toy=toy, weightGrams=weights[toy], defective=toy == "YOYO")


def AssemblyBay(ctx, x):
    items = yield w.when_all(
        [ctx.call_activity(manufacture, input=t) for t in x["toys"]]
    )
    good = [a for a in items if not a["defective"]]
    return dict(
        crateId=x["crateId"],
        itemCount=len(items),
        built=len(good),
        defective=[a["toy"] for a in items if a["defective"]],
        totalWeightGrams=sum(a["weightGrams"] for a in good),
    )


workflows = [AssemblyBay]
activities = [manufacture]
