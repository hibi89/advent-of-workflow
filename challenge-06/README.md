# 06 · Vacuum Tube Failure

Each tube increments its own instance-scoped counter via the Dapr state API. The closed supplier raises SupplierClosed without a retry policy. See common.py for retry settings and state access.

[Official task](https://github.com/diagrid-labs/advent-of-workflow/issues/13) · [Code](solution.py) · [Input](input.json) · [Run instructions](../RUN.md)

- [ice-6-23b317](history-6.png) · [Recorded output](run-6.json)
