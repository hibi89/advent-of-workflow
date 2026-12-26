from common import w, timedelta


def score_conduct(ctx, x):
    return sum(d["points"] for d in x["deeds"])


def NiceList(ctx, x):
    score = yield ctx.call_activity(score_conduct, input=x)
    band = "naughty" if score < 40 else "nice" if score > 60 else "grey"
    verdict, source = band, "automatic"
    if band == "grey":
        vote = ctx.wait_for_external_event("verdict")
        timer = ctx.create_timer(timedelta(seconds=25))
        winner = yield w.when_any([vote, timer])
        verdict, source = (
            (vote.get_result()["verdict"], "operator")
            if winner == vote
            else ("nice", "timeout")
        )
    return dict(
        score=score,
        band=band,
        verdict=verdict,
        decidedBy=source,
        giftBudget=100 if verdict == "nice" else 0,
    )


workflows = [NiceList]
activities = [score_conduct]
