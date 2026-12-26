import os, subprocess as sp, time, pathlib as pl

P = pl.Path
children = []
os.environ.update(
    DAPR_HOST_IP="127.0.0.1",
    NO_PROXY="localhost,127.0.0.1",
    DEVDASHBOARD_TELEMETRY_OPTOUT="true",
    DEVDASHBOARD_IN_CONTAINER="true",
    DEVDASHBOARD_APP_COUNT="3",
    DEVDASHBOARD_NO_PROMOTION="true",
)


def run(label, cmd):
    p = sp.Popen(
        cmd.split(),
        stdout=open(label + ".log", "w"),
        stderr=sp.STDOUT,
        creationflags=sp.CREATE_NO_WINDOW,
    )
    children.append(p)


try:
    local = " --listen-address 127.0.0.1 --healthz-listen-address 127.0.0.1 --metrics-listen-address 127.0.0.1"
    run(
        "placement",
        "placement/placement.exe --healthz-port 18101 --metrics-port 19101" + local,
    )
    run(
        "scheduler",
        "scheduler/scheduler.exe --healthz-port 18102 --metrics-port 19102 --override-broadcast-host-port 127.0.0.1:50006"
        + local,
    )
    time.sleep(4)
    for i, app in enumerate(["station", "southern-workshop", "hangar"]):
        h, g = 3510 + i, 15101 + i
        for k, v in dict(
            ID=app, DAPR_HTTP=f"http://127.0.0.1:{h}", DAPR_GRPC=f"127.0.0.1:{g}"
        ).items():
            os.environ[f"DEVDASHBOARD_APP_{i}_{k}"] = v
        run(
            app,
            f"daprd/daprd.exe --app-id {app} --dapr-http-port {h} --dapr-grpc-port {g} --dapr-internal-grpc-port {15201 + i} --dapr-internal-grpc-listen-address 127.0.0.1 --dapr-listen-addresses 127.0.0.1 --metrics-listen-address 127.0.0.1 --metrics-port {19110 + i} --placement-host-address 127.0.0.1:50005 --scheduler-host-address 127.0.0.1:50006 --resources-path components --config config.yaml",
        )
        time.sleep(1)
    run(
        "dashboard",
        "dash/diagrid-dev-dashboard.exe --mode compose --bind 127.0.0.1 --port 9090 --no-open",
    )
    while not P("stop2").exists() and all(p.poll() is None for p in children):
        time.sleep(1)
finally:
    for p in reversed(children):
        if p.poll() is None:
            p.terminate()
    print([p.wait() for p in children])
