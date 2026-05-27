# leakwatch

> **Memory growth detector. with leakwatch() shows exactly what allocated**

[![Python](https://img.shields.io/badge/python-3.10+-blue)](https://www.python.org)
[![PyPI](https://img.shields.io/pypi/v/leakwatch)](https://pypi.org/project/leakwatch)
[![License](https://img.shields.io/badge/license-MIT-green)](LICENSE)

## Install

```bash
pip install leakwatch
```

## The problem

Python background workers accumulate memory over hours. `tracemalloc` exists but is low-level and painful to set up. You need to know *what* grew, *where*, and *how much*.

## Usage

```python
from leakwatch import leakwatch

with leakwatch() as lw:
    data = [{"id": i, "name": f"user_{i}"} for i in range(100_000)]

# leakwatch: 45.2 KB grew (peak 52.1 KB)
#   Top allocations:
#     +44.8 KB (100000x dict) — myfile.py:5
```

### In tests

```python
def test_process_batch_doesnt_leak():
    with leakwatch(print_report=False) as lw:
        process_batch(get_records())
    
    lw.assert_no_leak(threshold_kb=50)  # fails test if > 50 KB grew
```

### In production workers

```python
from leakwatch import leakwatch
import logging

def run_worker_loop():
    while True:
        with leakwatch(print_report=False) as lw:
            process_next_job()
        if lw.total_grew_bytes > 1024 * 1024:  # 1 MB
            logging.warning(f"Worker leak: {lw}")
```

## Architecture

```
leakwatch/
├── leakwatch/
│   ├── __init__.py   # public API
│   └── *.py          # core implementation
└── tests/
    └── test_*.py     # 3 passed — no API key needed
```

## License

MIT © [bhupendra05](https://github.com/bhupendra05)

---

*Part of the [bhupendra05 developer tools collection](https://github.com/bhupendra05)*
