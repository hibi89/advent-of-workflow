def extract_wishes(ctx, x):
    catalogue = {
        "bicycle": "BIK",
        "chemistry set": "CHM",
        "kite": "KIT",
        "puppy": "PUP",
    }
    return dict(
        letterId=x["letterId"],
        child=x["child"],
        wishes=[v for k, v in catalogue.items() if k in x["text"].casefold()],
    )


def check_nice_list(ctx, x):
    return dict(x, niceScore={"Ada": 92, "Bo": 50, "Cy": 31}[x["child"]])


def assign_gift(ctx, x):
    prefix = "GIFT-" + x["wishes"][0] if x["niceScore"] >= 70 else "COAL"
    return dict(x, giftCode=prefix + "-" + x["letterId"].split("-")[-1])


def Letter(ctx, x):
    for op in [extract_wishes, check_nice_list, assign_gift]:
        x = yield ctx.call_activity(op, input=x)
    return x


workflows = [Letter]
activities = [extract_wishes, check_nice_list, assign_gift]
