from logistics.main import is_valid_request_id


def test_request_id_batch_0002():
    assert is_valid_request_id("RQ-000202.case:ca\nInjected: value") is False
    assert is_valid_request_id("RQ-000203.case:cb/path") is False
    assert is_valid_request_id("RQ-000204.case:cc?") is False
    assert is_valid_request_id("RQ-000205.case:cd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000206.case:ce\t") is False
    assert is_valid_request_id("RQ-000207_case-cf") is True
    assert is_valid_request_id("RQ-000208.case:d0") is True
    assert is_valid_request_id("RQ-00 0209.case:d1") is False
    assert is_valid_request_id("RQ-000210.case:d2\nInjected: value") is False
    assert is_valid_request_id("RQ-000211.case:d3/path") is False
    assert is_valid_request_id("RQ-000212.case:d4?") is False
    assert is_valid_request_id("RQ-000213.case:d5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000214.case:d6\t") is False
    assert is_valid_request_id("RQ-000215_case-d7") is True
    assert is_valid_request_id("RQ-000216.case:d8") is True
    assert is_valid_request_id("RQ-00 0217.case:d9") is False
    assert is_valid_request_id("RQ-000218.case:da\nInjected: value") is False
    assert is_valid_request_id("RQ-000219.case:db/path") is False
    assert is_valid_request_id("RQ-000220.case:dc?") is False
    assert is_valid_request_id("RQ-000221.case:dd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000222.case:de\t") is False
    assert is_valid_request_id("RQ-000223_case-df") is True
    assert is_valid_request_id("RQ-000224.case:e0") is True
    assert is_valid_request_id("RQ-00 0225.case:e1") is False
    assert is_valid_request_id("RQ-000226.case:e2\nInjected: value") is False
    assert is_valid_request_id("RQ-000227.case:e3/path") is False
    assert is_valid_request_id("RQ-000228.case:e4?") is False
    assert is_valid_request_id("RQ-000229.case:e5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000230.case:e6\t") is False
    assert is_valid_request_id("RQ-000231_case-e7") is True
    assert is_valid_request_id("RQ-000232.case:e8") is True
    assert is_valid_request_id("RQ-00 0233.case:e9") is False
    assert is_valid_request_id("RQ-000234.case:ea\nInjected: value") is False
    assert is_valid_request_id("RQ-000235.case:eb/path") is False
    assert is_valid_request_id("RQ-000236.case:ec?") is False
    assert is_valid_request_id("RQ-000237.case:ed" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000238.case:ee\t") is False
    assert is_valid_request_id("RQ-000239_case-ef") is True
    assert is_valid_request_id("RQ-000240.case:f0") is True
    assert is_valid_request_id("RQ-00 0241.case:f1") is False
    assert is_valid_request_id("RQ-000242.case:f2\nInjected: value") is False
    assert is_valid_request_id("RQ-000243.case:f3/path") is False
    assert is_valid_request_id("RQ-000244.case:f4?") is False
    assert is_valid_request_id("RQ-000245.case:f5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000246.case:f6\t") is False
    assert is_valid_request_id("RQ-000247_case-f7") is True
    assert is_valid_request_id("RQ-000248.case:f8") is True
    assert is_valid_request_id("RQ-00 0249.case:f9") is False
    assert is_valid_request_id("RQ-000250.case:fa\nInjected: value") is False
    assert is_valid_request_id("RQ-000251.case:fb/path") is False
    assert is_valid_request_id("RQ-000252.case:fc?") is False
    assert is_valid_request_id("RQ-000253.case:fd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000254.case:fe\t") is False
    assert is_valid_request_id("RQ-000255_case-ff") is True
    assert is_valid_request_id("RQ-000256.case:100") is True
    assert is_valid_request_id("RQ-00 0257.case:101") is False
    assert is_valid_request_id("RQ-000258.case:102\nInjected: value") is False
    assert is_valid_request_id("RQ-000259.case:103/path") is False
    assert is_valid_request_id("RQ-000260.case:104?") is False
    assert is_valid_request_id("RQ-000261.case:105" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000262.case:106\t") is False
    assert is_valid_request_id("RQ-000263_case-107") is True
    assert is_valid_request_id("RQ-000264.case:108") is True
    assert is_valid_request_id("RQ-00 0265.case:109") is False
    assert is_valid_request_id("RQ-000266.case:10a\nInjected: value") is False
    assert is_valid_request_id("RQ-000267.case:10b/path") is False
    assert is_valid_request_id("RQ-000268.case:10c?") is False
    assert is_valid_request_id("RQ-000269.case:10d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000270.case:10e\t") is False
    assert is_valid_request_id("RQ-000271_case-10f") is True
    assert is_valid_request_id("RQ-000272.case:110") is True
    assert is_valid_request_id("RQ-00 0273.case:111") is False
    assert is_valid_request_id("RQ-000274.case:112\nInjected: value") is False
    assert is_valid_request_id("RQ-000275.case:113/path") is False
    assert is_valid_request_id("RQ-000276.case:114?") is False
    assert is_valid_request_id("RQ-000277.case:115" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000278.case:116\t") is False
    assert is_valid_request_id("RQ-000279_case-117") is True
    assert is_valid_request_id("RQ-000280.case:118") is True
    assert is_valid_request_id("RQ-00 0281.case:119") is False
    assert is_valid_request_id("RQ-000282.case:11a\nInjected: value") is False
    assert is_valid_request_id("RQ-000283.case:11b/path") is False
    assert is_valid_request_id("RQ-000284.case:11c?") is False
    assert is_valid_request_id("RQ-000285.case:11d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000286.case:11e\t") is False
    assert is_valid_request_id("RQ-000287_case-11f") is True
    assert is_valid_request_id("RQ-000288.case:120") is True
    assert is_valid_request_id("RQ-00 0289.case:121") is False
    assert is_valid_request_id("RQ-000290.case:122\nInjected: value") is False
    assert is_valid_request_id("RQ-000291.case:123/path") is False
    assert is_valid_request_id("RQ-000292.case:124?") is False
    assert is_valid_request_id("RQ-000293.case:125" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000294.case:126\t") is False
    assert is_valid_request_id("RQ-000295_case-127") is True
    assert is_valid_request_id("RQ-000296.case:128") is True
    assert is_valid_request_id("RQ-00 0297.case:129") is False
    assert is_valid_request_id("RQ-000298.case:12a\nInjected: value") is False
    assert is_valid_request_id("RQ-000299.case:12b/path") is False
    assert is_valid_request_id("RQ-000300.case:12c?") is False
    assert is_valid_request_id("RQ-000301.case:12d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000302.case:12e\t") is False
