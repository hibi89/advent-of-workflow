# 12 · Christmas Eve Launch

Patterns: fan-out/fan-in, child workflows, activity retry policy and an external event. station calls fuel_sleigh on hangar. I used the Dapr Python management client to schedule_new_workflow, get_workflow_state at ready for release, raise_workflow_event (go-no-go with go) and get_workflow_state for the result.

[Official task](https://github.com/diagrid-labs/advent-of-workflow/issues/19) · [Code](solution.py) · [Input](input.json) · [Run instructions](../RUN.md)

- [ice-12-80cbf5](history-12.png) · [Recorded output](run-12.json)
- [Three running sidecars](../apps.png)
