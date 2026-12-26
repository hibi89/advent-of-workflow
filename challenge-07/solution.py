from common import w, retry


def reserve_stock(ctx, x):
    return dict(toy=x["toy"], quantity=x["quantity"])


def reserve_wrapping_line(ctx, x):
    return x["wrappingLine"]


def reserve_sleigh_bay(ctx, x):
    return x["sleighBay"]


def assign_pilot(ctx, x):
    if not x["pilotAvailable"]:
        raise RuntimeError("pilot unavailable")
    return x["pilot"]


def release_stock(ctx, x):
    return dict(released=x)


def release_wrapping_line(ctx, x):
    return dict(released=x)


def release_sleigh_bay(ctx, x):
    return dict(released=x)


def Booking(ctx, x):
    stack = []
    steps = [
        (reserve_stock, release_stock),
        (reserve_wrapping_line, release_wrapping_line),
        (reserve_sleigh_bay, release_sleigh_bay),
        (assign_pilot, None),
    ]
    for reserve, release in steps:
        try:
            receipt = yield ctx.call_activity(reserve, input=x, retry_policy=retry())
        except w.TaskFailedError:
            undone = []
            for _, undo, token in reversed(stack):
                yield ctx.call_activity(undo, input=token)
                undone.append(undo.__name__)
            return dict(
                status="compensated",
                failedStep=reserve.__name__,
                completed=[r[0] for r in stack],
                compensations=undone,
                compensationsRun=len(undone),
            )
        stack.append((reserve.__name__, release, receipt))
    return dict(status="booked", compensationsRun=0)


workflows = [Booking]
activities = [
    reserve_stock,
    reserve_wrapping_line,
    reserve_sleigh_bay,
    assign_pilot,
    release_stock,
    release_wrapping_line,
    release_sleigh_bay,
]
