"""Bounded process/cgroup sampling; sampled peaks are explicitly lower bounds."""

from pathlib import Path
from threading import Event, Thread
from time import monotonic

import psutil


class ResourceSampler:
    def __init__(self, interval=0.02, cgroup=Path("/sys/fs/cgroup")):
        if not 0.005 <= interval <= 1:
            raise ValueError("sample interval must be between 5ms and 1s")
        self.interval, self.cgroup = interval, Path(cgroup)
        self.process = psutil.Process()
        self.stop = Event()
        self.samples, self.errors = 0, 0
        self.rss_peak = self.cgroup_sampled_peak = 0
        self.max_gap = 0.0
        self._previous = None

    def _read(self, name):
        try:
            return (self.cgroup / name).read_text().strip()
        except (OSError, UnicodeError):
            return None

    def _sample(self):
        now = monotonic()
        if self._previous is not None:
            self.max_gap = max(self.max_gap, now - self._previous)
        self._previous = now
        try:
            self.rss_peak = max(self.rss_peak, self.process.memory_info().rss)
            memory = self._read("memory.current")
            if memory and memory.isdecimal():
                self.cgroup_sampled_peak = max(self.cgroup_sampled_peak, int(memory))
            self.samples += 1
        except (OSError, psutil.Error):
            self.errors += 1

    def _run(self):
        while not self.stop.wait(self.interval):
            self._sample()

    def __enter__(self):
        self.started = monotonic()
        cpu = self.process.cpu_times()
        self.cpu_start = cpu.user + cpu.system
        self.rss_start = self.process.memory_info().rss
        self.events_start = self._read("memory.events")
        self._sample()
        self.thread = Thread(target=self._run, name="resource-sampler", daemon=True)
        self.thread.start()
        return self

    def __exit__(self, *_):
        self.stop.set()
        self.thread.join(timeout=2)
        if self.thread.is_alive():
            raise RuntimeError("resource sampler did not stop")
        self._sample()
        cpu = self.process.cpu_times()
        peak = self._read("memory.peak")
        self.receipt = dict(
            elapsed_seconds=monotonic() - self.started,
            process_cpu_seconds=cpu.user + cpu.system - self.cpu_start,
            process_rss_start_bytes=self.rss_start,
            process_rss_end_bytes=self.process.memory_info().rss,
            sampled_process_peak_rss_bytes=self.rss_peak,
            sampled_cgroup_peak_bytes=self.cgroup_sampled_peak or None,
            kernel_cgroup_lifetime_peak_bytes=int(peak) if peak and peak.isdecimal() else None,
            cgroup_memory_events_before=self.events_start,
            cgroup_memory_events_after=self._read("memory.events"),
            samples=self.samples,
            sampling_errors=self.errors,
            requested_interval_seconds=self.interval,
            maximum_observed_gap_seconds=self.max_gap,
            sampler_thread_stopped=True,
            scope="Current process RSS; whole cgroup includes cache/runtime. Sampled peaks are lower bounds. Kernel peak covers this container lifetime, not just the measured region.",
        )
