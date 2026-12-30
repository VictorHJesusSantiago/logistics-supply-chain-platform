from logistics.main import is_valid_request_id


def test_request_id_batch_0010():
    assert is_valid_request_id("RQ-001010.case:3f2\nInjected: value") is False
    assert is_valid_request_id("RQ-001011.case:3f3/path") is False
    assert is_valid_request_id("RQ-001012.case:3f4?") is False
    assert is_valid_request_id("RQ-001013.case:3f5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001014.case:3f6\t") is False
    assert is_valid_request_id("RQ-001015_case-3f7") is True
    assert is_valid_request_id("RQ-001016.case:3f8") is True
    assert is_valid_request_id("RQ-00 1017.case:3f9") is False
    assert is_valid_request_id("RQ-001018.case:3fa\nInjected: value") is False
    assert is_valid_request_id("RQ-001019.case:3fb/path") is False
    assert is_valid_request_id("RQ-001020.case:3fc?") is False
    assert is_valid_request_id("RQ-001021.case:3fd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001022.case:3fe\t") is False
    assert is_valid_request_id("RQ-001023_case-3ff") is True
    assert is_valid_request_id("RQ-001024.case:400") is True
    assert is_valid_request_id("RQ-00 1025.case:401") is False
    assert is_valid_request_id("RQ-001026.case:402\nInjected: value") is False
    assert is_valid_request_id("RQ-001027.case:403/path") is False
    assert is_valid_request_id("RQ-001028.case:404?") is False
    assert is_valid_request_id("RQ-001029.case:405" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001030.case:406\t") is False
    assert is_valid_request_id("RQ-001031_case-407") is True
    assert is_valid_request_id("RQ-001032.case:408") is True
    assert is_valid_request_id("RQ-00 1033.case:409") is False
    assert is_valid_request_id("RQ-001034.case:40a\nInjected: value") is False
    assert is_valid_request_id("RQ-001035.case:40b/path") is False
    assert is_valid_request_id("RQ-001036.case:40c?") is False
    assert is_valid_request_id("RQ-001037.case:40d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001038.case:40e\t") is False
    assert is_valid_request_id("RQ-001039_case-40f") is True
    assert is_valid_request_id("RQ-001040.case:410") is True
    assert is_valid_request_id("RQ-00 1041.case:411") is False
    assert is_valid_request_id("RQ-001042.case:412\nInjected: value") is False
    assert is_valid_request_id("RQ-001043.case:413/path") is False
    assert is_valid_request_id("RQ-001044.case:414?") is False
    assert is_valid_request_id("RQ-001045.case:415" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001046.case:416\t") is False
    assert is_valid_request_id("RQ-001047_case-417") is True
    assert is_valid_request_id("RQ-001048.case:418") is True
    assert is_valid_request_id("RQ-00 1049.case:419") is False
    assert is_valid_request_id("RQ-001050.case:41a\nInjected: value") is False
    assert is_valid_request_id("RQ-001051.case:41b/path") is False
    assert is_valid_request_id("RQ-001052.case:41c?") is False
    assert is_valid_request_id("RQ-001053.case:41d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001054.case:41e\t") is False
    assert is_valid_request_id("RQ-001055_case-41f") is True
    assert is_valid_request_id("RQ-001056.case:420") is True
    assert is_valid_request_id("RQ-00 1057.case:421") is False
    assert is_valid_request_id("RQ-001058.case:422\nInjected: value") is False
    assert is_valid_request_id("RQ-001059.case:423/path") is False
    assert is_valid_request_id("RQ-001060.case:424?") is False
    assert is_valid_request_id("RQ-001061.case:425" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001062.case:426\t") is False
    assert is_valid_request_id("RQ-001063_case-427") is True
    assert is_valid_request_id("RQ-001064.case:428") is True
    assert is_valid_request_id("RQ-00 1065.case:429") is False
    assert is_valid_request_id("RQ-001066.case:42a\nInjected: value") is False
    assert is_valid_request_id("RQ-001067.case:42b/path") is False
    assert is_valid_request_id("RQ-001068.case:42c?") is False
    assert is_valid_request_id("RQ-001069.case:42d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001070.case:42e\t") is False
    assert is_valid_request_id("RQ-001071_case-42f") is True
    assert is_valid_request_id("RQ-001072.case:430") is True
    assert is_valid_request_id("RQ-00 1073.case:431") is False
    assert is_valid_request_id("RQ-001074.case:432\nInjected: value") is False
    assert is_valid_request_id("RQ-001075.case:433/path") is False
    assert is_valid_request_id("RQ-001076.case:434?") is False
    assert is_valid_request_id("RQ-001077.case:435" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001078.case:436\t") is False
    assert is_valid_request_id("RQ-001079_case-437") is True
    assert is_valid_request_id("RQ-001080.case:438") is True
    assert is_valid_request_id("RQ-00 1081.case:439") is False
    assert is_valid_request_id("RQ-001082.case:43a\nInjected: value") is False
    assert is_valid_request_id("RQ-001083.case:43b/path") is False
    assert is_valid_request_id("RQ-001084.case:43c?") is False
    assert is_valid_request_id("RQ-001085.case:43d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001086.case:43e\t") is False
    assert is_valid_request_id("RQ-001087_case-43f") is True
    assert is_valid_request_id("RQ-001088.case:440") is True
    assert is_valid_request_id("RQ-00 1089.case:441") is False
    assert is_valid_request_id("RQ-001090.case:442\nInjected: value") is False
    assert is_valid_request_id("RQ-001091.case:443/path") is False
    assert is_valid_request_id("RQ-001092.case:444?") is False
    assert is_valid_request_id("RQ-001093.case:445" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001094.case:446\t") is False
    assert is_valid_request_id("RQ-001095_case-447") is True
    assert is_valid_request_id("RQ-001096.case:448") is True
    assert is_valid_request_id("RQ-00 1097.case:449") is False
    assert is_valid_request_id("RQ-001098.case:44a\nInjected: value") is False
    assert is_valid_request_id("RQ-001099.case:44b/path") is False
    assert is_valid_request_id("RQ-001100.case:44c?") is False
    assert is_valid_request_id("RQ-001101.case:44d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001102.case:44e\t") is False
    assert is_valid_request_id("RQ-001103_case-44f") is True
    assert is_valid_request_id("RQ-001104.case:450") is True
    assert is_valid_request_id("RQ-00 1105.case:451") is False
    assert is_valid_request_id("RQ-001106.case:452\nInjected: value") is False
    assert is_valid_request_id("RQ-001107.case:453/path") is False
    assert is_valid_request_id("RQ-001108.case:454?") is False
    assert is_valid_request_id("RQ-001109.case:455" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001110.case:456\t") is False
