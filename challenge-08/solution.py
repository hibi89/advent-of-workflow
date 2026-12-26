from common import timedelta


def stage_done(ctx, x):
    return dict(stage=x, status="complete")


def Stage(ctx, x):
    return (yield ctx.call_activity(stage_done, input=x))


def Mission(ctx, x):
    done = []
    for stage in x["stages"]:
        if done:
            ctx.set_custom_status("hold")
            yield ctx.create_timer(timedelta(seconds=x["holdSeconds"]))
        done.append((yield ctx.call_child_workflow(Stage, input=stage)))
    ctx.set_custom_status("awaiting decision")
    decision = yield ctx.wait_for_external_event("go-no-go")
    go = decision["decision"] == "go"
    if go:
        done.append((yield ctx.call_child_workflow(Stage, input="ignite")))
    return dict(
        status="launched" if go else "scrubbed", stages=done, stagesCompleted=len(done)
    )


workflows = [Mission, Stage]
activities = [stage_done]
