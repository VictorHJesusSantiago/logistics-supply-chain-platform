from logistics.main import is_valid_request_id


def test_request_id_batch_0003():
    assert is_valid_request_id("RQ-000303_case-12f") is True
    assert is_valid_request_id("RQ-000304.case:130") is True
    assert is_valid_request_id("RQ-00 0305.case:131") is False
    assert is_valid_request_id("RQ-000306.case:132\nInjected: value") is False
    assert is_valid_request_id("RQ-000307.case:133/path") is False
    assert is_valid_request_id("RQ-000308.case:134?") is False
    assert is_valid_request_id("RQ-000309.case:135" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000310.case:136\t") is False
    assert is_valid_request_id("RQ-000311_case-137") is True
    assert is_valid_request_id("RQ-000312.case:138") is True
    assert is_valid_request_id("RQ-00 0313.case:139") is False
    assert is_valid_request_id("RQ-000314.case:13a\nInjected: value") is False
    assert is_valid_request_id("RQ-000315.case:13b/path") is False
    assert is_valid_request_id("RQ-000316.case:13c?") is False
    assert is_valid_request_id("RQ-000317.case:13d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000318.case:13e\t") is False
    assert is_valid_request_id("RQ-000319_case-13f") is True
    assert is_valid_request_id("RQ-000320.case:140") is True
    assert is_valid_request_id("RQ-00 0321.case:141") is False
    assert is_valid_request_id("RQ-000322.case:142\nInjected: value") is False
    assert is_valid_request_id("RQ-000323.case:143/path") is False
    assert is_valid_request_id("RQ-000324.case:144?") is False
    assert is_valid_request_id("RQ-000325.case:145" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000326.case:146\t") is False
    assert is_valid_request_id("RQ-000327_case-147") is True
    assert is_valid_request_id("RQ-000328.case:148") is True
    assert is_valid_request_id("RQ-00 0329.case:149") is False
    assert is_valid_request_id("RQ-000330.case:14a\nInjected: value") is False
    assert is_valid_request_id("RQ-000331.case:14b/path") is False
    assert is_valid_request_id("RQ-000332.case:14c?") is False
    assert is_valid_request_id("RQ-000333.case:14d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000334.case:14e\t") is False
    assert is_valid_request_id("RQ-000335_case-14f") is True
    assert is_valid_request_id("RQ-000336.case:150") is True
    assert is_valid_request_id("RQ-00 0337.case:151") is False
    assert is_valid_request_id("RQ-000338.case:152\nInjected: value") is False
    assert is_valid_request_id("RQ-000339.case:153/path") is False
    assert is_valid_request_id("RQ-000340.case:154?") is False
    assert is_valid_request_id("RQ-000341.case:155" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000342.case:156\t") is False
    assert is_valid_request_id("RQ-000343_case-157") is True
    assert is_valid_request_id("RQ-000344.case:158") is True
    assert is_valid_request_id("RQ-00 0345.case:159") is False
    assert is_valid_request_id("RQ-000346.case:15a\nInjected: value") is False
    assert is_valid_request_id("RQ-000347.case:15b/path") is False
    assert is_valid_request_id("RQ-000348.case:15c?") is False
    assert is_valid_request_id("RQ-000349.case:15d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000350.case:15e\t") is False
    assert is_valid_request_id("RQ-000351_case-15f") is True
    assert is_valid_request_id("RQ-000352.case:160") is True
    assert is_valid_request_id("RQ-00 0353.case:161") is False
    assert is_valid_request_id("RQ-000354.case:162\nInjected: value") is False
    assert is_valid_request_id("RQ-000355.case:163/path") is False
    assert is_valid_request_id("RQ-000356.case:164?") is False
    assert is_valid_request_id("RQ-000357.case:165" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000358.case:166\t") is False
    assert is_valid_request_id("RQ-000359_case-167") is True
    assert is_valid_request_id("RQ-000360.case:168") is True
    assert is_valid_request_id("RQ-00 0361.case:169") is False
    assert is_valid_request_id("RQ-000362.case:16a\nInjected: value") is False
    assert is_valid_request_id("RQ-000363.case:16b/path") is False
    assert is_valid_request_id("RQ-000364.case:16c?") is False
    assert is_valid_request_id("RQ-000365.case:16d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000366.case:16e\t") is False
    assert is_valid_request_id("RQ-000367_case-16f") is True
    assert is_valid_request_id("RQ-000368.case:170") is True
    assert is_valid_request_id("RQ-00 0369.case:171") is False
    assert is_valid_request_id("RQ-000370.case:172\nInjected: value") is False
    assert is_valid_request_id("RQ-000371.case:173/path") is False
    assert is_valid_request_id("RQ-000372.case:174?") is False
    assert is_valid_request_id("RQ-000373.case:175" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000374.case:176\t") is False
    assert is_valid_request_id("RQ-000375_case-177") is True
    assert is_valid_request_id("RQ-000376.case:178") is True
    assert is_valid_request_id("RQ-00 0377.case:179") is False
    assert is_valid_request_id("RQ-000378.case:17a\nInjected: value") is False
    assert is_valid_request_id("RQ-000379.case:17b/path") is False
    assert is_valid_request_id("RQ-000380.case:17c?") is False
    assert is_valid_request_id("RQ-000381.case:17d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000382.case:17e\t") is False
    assert is_valid_request_id("RQ-000383_case-17f") is True
    assert is_valid_request_id("RQ-000384.case:180") is True
    assert is_valid_request_id("RQ-00 0385.case:181") is False
    assert is_valid_request_id("RQ-000386.case:182\nInjected: value") is False
    assert is_valid_request_id("RQ-000387.case:183/path") is False
    assert is_valid_request_id("RQ-000388.case:184?") is False
    assert is_valid_request_id("RQ-000389.case:185" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000390.case:186\t") is False
    assert is_valid_request_id("RQ-000391_case-187") is True
    assert is_valid_request_id("RQ-000392.case:188") is True
    assert is_valid_request_id("RQ-00 0393.case:189") is False
    assert is_valid_request_id("RQ-000394.case:18a\nInjected: value") is False
    assert is_valid_request_id("RQ-000395.case:18b/path") is False
    assert is_valid_request_id("RQ-000396.case:18c?") is False
    assert is_valid_request_id("RQ-000397.case:18d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000398.case:18e\t") is False
    assert is_valid_request_id("RQ-000399_case-18f") is True
    assert is_valid_request_id("RQ-000400.case:190") is True
    assert is_valid_request_id("RQ-00 0401.case:191") is False
    assert is_valid_request_id("RQ-000402.case:192\nInjected: value") is False
    assert is_valid_request_id("RQ-000403.case:193/path") is False
