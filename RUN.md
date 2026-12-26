# Reproduce the 12 workflows

Windows x64 · Python 3.11 · run all commands from the repository root. Use a fresh working directory. These are local, synthetic exercises. The public HTTP controller is bound to loopback only and is for testing on a trusted machine. Do not expose it on a shared network.

## Offline review

Run `python verify.py` to check the 15 saved outputs. Each challenge folder has the exact input, Python source, status output and original Dev Dashboard capture. The terminal states are from SDK or API reads. A rerun inherits the original creation time. The dashboard is in compose discovery mode with explicit loopback endpoints for three Windows sidecars.

## Live setup

1. Install `python -m pip install -r requirements.txt`. Use the same environment for every terminal.
2. Extract the Windows amd64 [Dapr 1.19.3 binaries](https://github.com/dapr/dapr/releases/tag/v1.19.3) into daprd/daprd.exe, scheduler/scheduler.exe and placement/placement.exe. Extract [Dashboard 0.0.32](https://github.com/diagridio/dev-dashboard/releases/tag/v0.0.32) into dash/diagrid-dev-dashboard.exe. Check release hashes. Leave ports 3510–12, 15101–03, 15201–03, 9090, 18088, 18101–02, 19101–02, 19110–12 and local Dapr control-plane ports free.
3. Start `python infra.py`. All sidecars share the same local SQLite state store and load config.yaml. Open http://127.0.0.1:9090. Run the commands below in separate terminals.

```text
python worker.py station v1
python worker.py southern-workshop v2
python worker.py hangar v2
python control.py
```

## Manage runs

The CLI creates a fresh ID for each + argument. An ID file lets separate invocations address the same run. A bare number reads status, ~ waits in the client, ! raises an event. Use the status command again if a run is still pending.

```text
python ops.py +1 +2 +3a +3b +4 +5 +6 +7 +9a +10 +11 +12
python ops.py ~4 "!3a" 9a 11 12
python ops.py "!11" "!12" ~3 1 2 3a 4 5 6 7 10 11 12
python ops.py ~25 3b
```

Raise shipment-confirmed after the carrier wait starts and within 60 seconds. Check that ChristmasEve is ready for release before sending go. For 09 leave RouteV1 waiting. Stop only the station worker (Ctrl+C), start `python worker.py station v2`, and run `python ops.py +9b ~2 "!9a" "!9b" ~5 9a 9b`. Each version is scheduled by its exact name.

## Mission Control

Run `python mission.py` with the API running. It drives two launches with real 30-second holds. Inspect both histories before `python mission.py purge` removes only these two test IDs. The local API at http://127.0.0.1:18088 accepts POST /start with challenge-08/input.json and returns HTTP 202 with statusUrl. GET /{id} reads state. POST /{id}/{action} accepts JSON. Use {} for pause, resume, terminate or purge, {"decision":"go"} or {"decision":"no-go"} for go-no-go, and {"eventId":1} for rerun from the first created child in the supplied case.

Stop workers, API and infrastructure with Ctrl+C. Use fresh IDs for new runs. Attempt counters assume a single retry chain per instance and item, as in the supplied inputs. The local SQLite setup is a single-host test fixture.
