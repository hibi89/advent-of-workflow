import os
from datetime import timedelta
import dapr.ext.workflow as w
from dapr.clients import DaprClient

weights = dict(
    TRAIN=1200,
    DOLL=450,
    KITE=300,
    ROBOT=2100,
    DRUM=950,
    BLOCKS=600,
    PUZZLE=350,
    YOYO=80,
)


def retry():
    return w.RetryPolicy(
        first_retry_interval=timedelta(seconds=1),
        max_number_of_attempts=3,
        backoff_coefficient=2,
        max_retry_interval=timedelta(seconds=4),
    )


def attempt(instance, key):
    # Each supplied challenge has one serial retry chain per instance/key.
    ref = f"{instance}-{key}"
    with DaprClient(address="127.0.0.1:" + os.environ["DAPR_GRPC_PORT"]) as db:
        n = int(db.get_state("statestore", ref).data or b"0") + 1
        db.save_state("statestore", ref, str(n))
        return n
