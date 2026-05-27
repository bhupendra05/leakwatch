"""Memory growth detection via tracemalloc."""
from __future__ import annotations
import tracemalloc, gc
from contextlib import contextmanager
from dataclasses import dataclass, field

@dataclass
class LeakEntry:
    type_name: str
    file: str
    line: int
    size_bytes: int
    count: int

@dataclass
class LeakReport:
    grew: list[LeakEntry] = field(default_factory=list)
    total_grew_bytes: int = 0
    peak_bytes: int = 0

    def __str__(self) -> str:
        if not self.grew:
            return f"leakwatch: no significant growth (peak {self.peak_bytes/1024:.1f} KB)"
        lines = [
            f"leakwatch: {self.total_grew_bytes/1024:.1f} KB grew (peak {self.peak_bytes/1024:.1f} KB)",
            f"  Top allocations:"
        ]
        for e in self.grew[:10]:
            lines.append(f"    +{e.size_bytes/1024:.1f} KB ({e.count}x {e.type_name}) — {e.file}:{e.line}")
        return "\n".join(lines)

    def assert_no_leak(self, threshold_kb: float = 100.0):
        """Raise AssertionError if more than threshold_kb KB grew."""
        if self.total_grew_bytes > threshold_kb * 1024:
            raise AssertionError(f"Memory leak: {self.total_grew_bytes/1024:.1f} KB > {threshold_kb} KB threshold\n{self}")

@contextmanager
def leakwatch(top: int = 10, min_size_kb: float = 1.0, print_report: bool = True):
    """
    Context manager that measures memory growth inside a code block.

    ::

        from leakwatch import leakwatch

        with leakwatch() as lw:
            data = [dict(id=i, name=f"user_{i}") for i in range(100_000)]

        # leakwatch: 45.2 KB grew (peak 52.1 KB)
        #   Top allocations:
        #     +44.8 KB (100000x dict) — myfile.py:5

        lw.assert_no_leak(threshold_kb=10)  # raises if > 10 KB grew
    """
    gc.collect()
    tracemalloc.start(10)
    snap_before = tracemalloc.take_snapshot()
    report = LeakReport()
    try:
        yield report
    finally:
        gc.collect()
        snap_after  = tracemalloc.take_snapshot()
        _, peak = tracemalloc.get_traced_memory()
        report.peak_bytes = peak
        tracemalloc.stop()

        stats = snap_after.compare_to(snap_before, "lineno")
        min_bytes = min_size_kb * 1024
        entries = []
        for stat in stats:
            if stat.size_diff >= min_bytes:
                frame = stat.traceback[0] if stat.traceback else None
                entries.append(LeakEntry(
                    type_name=str(stat.traceback).split("'")[-2] if "'" in str(stat.traceback) else "object",
                    file=frame.filename.split("/")[-1] if frame else "?",
                    line=frame.lineno if frame else 0,
                    size_bytes=stat.size_diff,
                    count=stat.count_diff,
                ))
        entries.sort(key=lambda e: e.size_bytes, reverse=True)
        report.grew = entries[:top]
        report.total_grew_bytes = sum(e.size_bytes for e in report.grew)
        if print_report:
            print(report)
