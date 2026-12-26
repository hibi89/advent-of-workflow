import os, sys, importlib, time
from pathlib import Path


app, version = sys.argv[1:3]
port = {"station": "15101", "southern-workshop": "15102", "hangar": "15103"}[app]
os.environ.update(APP_ID=app, DAPR_GRPC_PORT=port)
os.environ["DAPR_HTTP_PORT"] = str(int(port) - 11591)
from common import w

runtime = w.WorkflowRuntime(host="127.0.0.1", port=port)
for i in range(1, 13):
    mod = importlib.import_module(f"challenge-{i:02d}.solution")
    if app == "station":
        for fn in mod.workflows:
            if version == "v1" and i == 9 and fn != mod.RouteV1:
                continue
            runtime.register_workflow(fn)
        for fn in mod.activities:
            if version == "v1" and i == 9 and fn == mod.check_airspace:
                continue
            runtime.register_activity(fn)
    elif (app, i) in [("southern-workshop", 11), ("hangar", 12)]:
        for fn in mod.remote:
            runtime.register_activity(fn)
runtime.start()
print(app, version, "ready", flush=True)
try:
    while not Path("stop-" + app + "-" + version).exists():
        time.sleep(0.3)
finally:
    runtime.shutdown()
