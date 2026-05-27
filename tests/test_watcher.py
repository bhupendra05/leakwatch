from leakwatch import leakwatch

def test_detects_growth():
    with leakwatch(print_report=False) as lw:
        data = [{"x": i} for i in range(10_000)]
    assert lw.total_grew_bytes > 0

def test_assert_no_leak_passes():
    with leakwatch(print_report=False) as lw:
        x = 1 + 1
    lw.assert_no_leak(threshold_kb=500)

def test_peak_recorded():
    with leakwatch(print_report=False) as lw:
        data = list(range(1000))
    assert lw.peak_bytes > 0
