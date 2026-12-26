from pathlib import Path
import json, time, urllib.request as u, sys
from opsclient import c


def api(route, payload=None):
    req = u.Request(
        "http://127.0.0.1:18088/" + route,
        data=None if payload is None else json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
    )
    with u.urlopen(req, timeout=12) as r:
        data = json.load(r)
        if payload is not None:
            print(time.time(), route, r.status, data, flush=True)
        return data


def until(ref, state):
    for i in range(105):
        x = api(ref)
        if state in [x["runtime_status"], x["serialized_custom_status"]]:
            return x
        if x["runtime_status"] == "FAILED":
            raise RuntimeError(x)
        time.sleep(1)
    raise TimeoutError(x)


if "purge" in sys.argv:
    for key in ["8a", "8b"]:
        ref = Path(key + ".id").read_text()
        api(ref + "/purge", {})
    quit()
for key in ["8a", "8b"]:
    if key == "8a":
        x = api(
            "start", json.loads(Path("submission/challenge-08/input.json").read_text())
        )
    else:
        event = next(e.event_id for e in c.get_workflow_history(ref) if e.is_rerunnable)
        print("from", event, flush=True)
        x = api(ref + "/rerun", dict(eventId=event))
    ref = x["instanceId"]
    Path(key + ".id").write_text(ref)
    print("GET", api(ref)["runtime_status"], flush=True)
    until(ref, "hold")
    api(ref + "/pause", {})
    until(ref, "SUSPENDED")
    api(ref + "/resume", {})
    until(ref, "awaiting decision")
    api(ref + "/go-no-go", dict(decision="go"))
    result = until(ref, "COMPLETED")
    print(result, flush=True)
    Path(key + ".result").write_text(json.dumps(result, indent=2))
