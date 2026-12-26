import sys, json, time, uuid
from pathlib import Path
import dapr.ext.workflow as w

c = w.DaprWorkflowClient(host="127.0.0.1", port="15101")
names = "- Letter AssemblyBay NiceList Monitor Relay VacuumBank Booking Mission RouteV1 Power Shipment ChristmasEve".split()


def start(n, k):
    num = int(n)
    x = json.loads(Path(f"submission/challenge-{num:02}/input.json").read_text())
    name = "RouteV2" if k == "9b" else names[num]
    ident = c.schedule_new_workflow(
        name, input=x, instance_id="ice-" + k + "-" + uuid.uuid4().hex[:6]
    )
    Path(k + ".id").write_text(ident)
    print(k, ident, flush=True)


def status(k):
    ident = Path(k + ".id").read_text()
    s = c.get_workflow_state(ident)
    if not s:
        return print(k, "missing")
    r = s.to_json()
    print(
        k,
        r["runtime_status"],
        r.get("serialized_custom_status"),
        str(r.get("failure_details", ""))[:220],
        r["serialized_output"],
        flush=True,
    )
    if r["runtime_status"] == "COMPLETED":
        Path(k + ".result").write_text(json.dumps(r, default=str, indent=2))


for arg in sys.argv[1:]:
    if arg.startswith("+"):
        start(arg[1:].rstrip("ab"), arg[1:])
    elif arg.startswith("!"):
        k = arg[1:]
        evt, data = {
            "3a": ("verdict", {"verdict": "naughty"}),
            "11": ("shipment-confirmed", {"carrier": "polar-express"}),
            "12": ("go-no-go", {"decision": "go"}),
        }.get(k, ("dispatch", {}))
        c.raise_workflow_event(Path(k + ".id").read_text(), evt, data=data)
    elif arg.startswith("~"):
        time.sleep(float(arg[1:]))
    else:
        status(arg)
