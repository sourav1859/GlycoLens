"""Soft compute admission/commit limits; these do not kill model computation."""

from contextlib import contextmanager
from threading import Event, Thread
from time import monotonic

import psutil

from .security import fail

MAX_SECONDS = 180
LEASE_SECONDS = 300
MAX_PROCESS_RSS = 2 * 1024**3
POLICY = dict(
    id="sandbox_single_worker_v1",
    soft_seconds=MAX_SECONDS,
    lease_seconds=LEASE_SECONDS,
    max_sampled_process_rss_bytes=MAX_PROCESS_RSS,
)


@contextmanager
def compute_budget():
    process = psutil.Process()
    peak = [process.memory_info().rss]
    if peak[0] > MAX_PROCESS_RSS:
        fail("MODEL_MEMORY_BUDGET_UNAVAILABLE", 429)
    stop = Event()

    def sample():
        while not stop.wait(0.025):
            peak[0] = max(peak[0], process.memory_info().rss)

    worker = Thread(target=sample, daemon=True)
    started = monotonic()
    worker.start()
    try:
        yield
        peak[0] = max(peak[0], process.memory_info().rss)
        if monotonic() - started > MAX_SECONDS or peak[0] > MAX_PROCESS_RSS:
            fail("COMPUTE_BUDGET_EXCEEDED_RECONCILE_STATUS", 429)
    finally:
        stop.set()
        worker.join(timeout=1)
