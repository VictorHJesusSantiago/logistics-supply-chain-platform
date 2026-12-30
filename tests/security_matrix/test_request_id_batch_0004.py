from logistics.main import is_valid_request_id


def test_request_id_batch_0004():
    assert is_valid_request_id("RQ-000404.case:194?") is False
    assert is_valid_request_id("RQ-000405.case:195" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000406.case:196\t") is False
    assert is_valid_request_id("RQ-000407_case-197") is True
    assert is_valid_request_id("RQ-000408.case:198") is True
    assert is_valid_request_id("RQ-00 0409.case:199") is False
    assert is_valid_request_id("RQ-000410.case:19a\nInjected: value") is False
    assert is_valid_request_id("RQ-000411.case:19b/path") is False
    assert is_valid_request_id("RQ-000412.case:19c?") is False
    assert is_valid_request_id("RQ-000413.case:19d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000414.case:19e\t") is False
    assert is_valid_request_id("RQ-000415_case-19f") is True
    assert is_valid_request_id("RQ-000416.case:1a0") is True
    assert is_valid_request_id("RQ-00 0417.case:1a1") is False
    assert is_valid_request_id("RQ-000418.case:1a2\nInjected: value") is False
    assert is_valid_request_id("RQ-000419.case:1a3/path") is False
    assert is_valid_request_id("RQ-000420.case:1a4?") is False
    assert is_valid_request_id("RQ-000421.case:1a5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000422.case:1a6\t") is False
    assert is_valid_request_id("RQ-000423_case-1a7") is True
    assert is_valid_request_id("RQ-000424.case:1a8") is True
    assert is_valid_request_id("RQ-00 0425.case:1a9") is False
    assert is_valid_request_id("RQ-000426.case:1aa\nInjected: value") is False
    assert is_valid_request_id("RQ-000427.case:1ab/path") is False
    assert is_valid_request_id("RQ-000428.case:1ac?") is False
    assert is_valid_request_id("RQ-000429.case:1ad" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000430.case:1ae\t") is False
    assert is_valid_request_id("RQ-000431_case-1af") is True
    assert is_valid_request_id("RQ-000432.case:1b0") is True
    assert is_valid_request_id("RQ-00 0433.case:1b1") is False
    assert is_valid_request_id("RQ-000434.case:1b2\nInjected: value") is False
    assert is_valid_request_id("RQ-000435.case:1b3/path") is False
    assert is_valid_request_id("RQ-000436.case:1b4?") is False
    assert is_valid_request_id("RQ-000437.case:1b5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000438.case:1b6\t") is False
    assert is_valid_request_id("RQ-000439_case-1b7") is True
    assert is_valid_request_id("RQ-000440.case:1b8") is True
    assert is_valid_request_id("RQ-00 0441.case:1b9") is False
    assert is_valid_request_id("RQ-000442.case:1ba\nInjected: value") is False
    assert is_valid_request_id("RQ-000443.case:1bb/path") is False
    assert is_valid_request_id("RQ-000444.case:1bc?") is False
    assert is_valid_request_id("RQ-000445.case:1bd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000446.case:1be\t") is False
    assert is_valid_request_id("RQ-000447_case-1bf") is True
    assert is_valid_request_id("RQ-000448.case:1c0") is True
    assert is_valid_request_id("RQ-00 0449.case:1c1") is False
    assert is_valid_request_id("RQ-000450.case:1c2\nInjected: value") is False
    assert is_valid_request_id("RQ-000451.case:1c3/path") is False
    assert is_valid_request_id("RQ-000452.case:1c4?") is False
    assert is_valid_request_id("RQ-000453.case:1c5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000454.case:1c6\t") is False
    assert is_valid_request_id("RQ-000455_case-1c7") is True
    assert is_valid_request_id("RQ-000456.case:1c8") is True
    assert is_valid_request_id("RQ-00 0457.case:1c9") is False
    assert is_valid_request_id("RQ-000458.case:1ca\nInjected: value") is False
    assert is_valid_request_id("RQ-000459.case:1cb/path") is False
    assert is_valid_request_id("RQ-000460.case:1cc?") is False
    assert is_valid_request_id("RQ-000461.case:1cd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000462.case:1ce\t") is False
    assert is_valid_request_id("RQ-000463_case-1cf") is True
    assert is_valid_request_id("RQ-000464.case:1d0") is True
    assert is_valid_request_id("RQ-00 0465.case:1d1") is False
    assert is_valid_request_id("RQ-000466.case:1d2\nInjected: value") is False
    assert is_valid_request_id("RQ-000467.case:1d3/path") is False
    assert is_valid_request_id("RQ-000468.case:1d4?") is False
    assert is_valid_request_id("RQ-000469.case:1d5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000470.case:1d6\t") is False
    assert is_valid_request_id("RQ-000471_case-1d7") is True
    assert is_valid_request_id("RQ-000472.case:1d8") is True
    assert is_valid_request_id("RQ-00 0473.case:1d9") is False
    assert is_valid_request_id("RQ-000474.case:1da\nInjected: value") is False
    assert is_valid_request_id("RQ-000475.case:1db/path") is False
    assert is_valid_request_id("RQ-000476.case:1dc?") is False
    assert is_valid_request_id("RQ-000477.case:1dd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000478.case:1de\t") is False
    assert is_valid_request_id("RQ-000479_case-1df") is True
    assert is_valid_request_id("RQ-000480.case:1e0") is True
    assert is_valid_request_id("RQ-00 0481.case:1e1") is False
    assert is_valid_request_id("RQ-000482.case:1e2\nInjected: value") is False
    assert is_valid_request_id("RQ-000483.case:1e3/path") is False
    assert is_valid_request_id("RQ-000484.case:1e4?") is False
    assert is_valid_request_id("RQ-000485.case:1e5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000486.case:1e6\t") is False
    assert is_valid_request_id("RQ-000487_case-1e7") is True
    assert is_valid_request_id("RQ-000488.case:1e8") is True
    assert is_valid_request_id("RQ-00 0489.case:1e9") is False
    assert is_valid_request_id("RQ-000490.case:1ea\nInjected: value") is False
    assert is_valid_request_id("RQ-000491.case:1eb/path") is False
    assert is_valid_request_id("RQ-000492.case:1ec?") is False
    assert is_valid_request_id("RQ-000493.case:1ed" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000494.case:1ee\t") is False
    assert is_valid_request_id("RQ-000495_case-1ef") is True
    assert is_valid_request_id("RQ-000496.case:1f0") is True
    assert is_valid_request_id("RQ-00 0497.case:1f1") is False
    assert is_valid_request_id("RQ-000498.case:1f2\nInjected: value") is False
    assert is_valid_request_id("RQ-000499.case:1f3/path") is False
    assert is_valid_request_id("RQ-000500.case:1f4?") is False
    assert is_valid_request_id("RQ-000501.case:1f5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000502.case:1f6\t") is False
    assert is_valid_request_id("RQ-000503_case-1f7") is True
    assert is_valid_request_id("RQ-000504.case:1f8") is True
