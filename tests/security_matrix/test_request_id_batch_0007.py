from logistics.main import is_valid_request_id


def test_request_id_batch_0007():
    assert is_valid_request_id("RQ-000707.case:2c3/path") is False
    assert is_valid_request_id("RQ-000708.case:2c4?") is False
    assert is_valid_request_id("RQ-000709.case:2c5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000710.case:2c6\t") is False
    assert is_valid_request_id("RQ-000711_case-2c7") is True
    assert is_valid_request_id("RQ-000712.case:2c8") is True
    assert is_valid_request_id("RQ-00 0713.case:2c9") is False
    assert is_valid_request_id("RQ-000714.case:2ca\nInjected: value") is False
    assert is_valid_request_id("RQ-000715.case:2cb/path") is False
    assert is_valid_request_id("RQ-000716.case:2cc?") is False
    assert is_valid_request_id("RQ-000717.case:2cd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000718.case:2ce\t") is False
    assert is_valid_request_id("RQ-000719_case-2cf") is True
    assert is_valid_request_id("RQ-000720.case:2d0") is True
    assert is_valid_request_id("RQ-00 0721.case:2d1") is False
    assert is_valid_request_id("RQ-000722.case:2d2\nInjected: value") is False
    assert is_valid_request_id("RQ-000723.case:2d3/path") is False
    assert is_valid_request_id("RQ-000724.case:2d4?") is False
    assert is_valid_request_id("RQ-000725.case:2d5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000726.case:2d6\t") is False
    assert is_valid_request_id("RQ-000727_case-2d7") is True
    assert is_valid_request_id("RQ-000728.case:2d8") is True
    assert is_valid_request_id("RQ-00 0729.case:2d9") is False
    assert is_valid_request_id("RQ-000730.case:2da\nInjected: value") is False
    assert is_valid_request_id("RQ-000731.case:2db/path") is False
    assert is_valid_request_id("RQ-000732.case:2dc?") is False
    assert is_valid_request_id("RQ-000733.case:2dd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000734.case:2de\t") is False
    assert is_valid_request_id("RQ-000735_case-2df") is True
    assert is_valid_request_id("RQ-000736.case:2e0") is True
    assert is_valid_request_id("RQ-00 0737.case:2e1") is False
    assert is_valid_request_id("RQ-000738.case:2e2\nInjected: value") is False
    assert is_valid_request_id("RQ-000739.case:2e3/path") is False
    assert is_valid_request_id("RQ-000740.case:2e4?") is False
    assert is_valid_request_id("RQ-000741.case:2e5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000742.case:2e6\t") is False
    assert is_valid_request_id("RQ-000743_case-2e7") is True
    assert is_valid_request_id("RQ-000744.case:2e8") is True
    assert is_valid_request_id("RQ-00 0745.case:2e9") is False
    assert is_valid_request_id("RQ-000746.case:2ea\nInjected: value") is False
    assert is_valid_request_id("RQ-000747.case:2eb/path") is False
    assert is_valid_request_id("RQ-000748.case:2ec?") is False
    assert is_valid_request_id("RQ-000749.case:2ed" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000750.case:2ee\t") is False
    assert is_valid_request_id("RQ-000751_case-2ef") is True
    assert is_valid_request_id("RQ-000752.case:2f0") is True
    assert is_valid_request_id("RQ-00 0753.case:2f1") is False
    assert is_valid_request_id("RQ-000754.case:2f2\nInjected: value") is False
    assert is_valid_request_id("RQ-000755.case:2f3/path") is False
    assert is_valid_request_id("RQ-000756.case:2f4?") is False
    assert is_valid_request_id("RQ-000757.case:2f5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000758.case:2f6\t") is False
    assert is_valid_request_id("RQ-000759_case-2f7") is True
    assert is_valid_request_id("RQ-000760.case:2f8") is True
    assert is_valid_request_id("RQ-00 0761.case:2f9") is False
    assert is_valid_request_id("RQ-000762.case:2fa\nInjected: value") is False
    assert is_valid_request_id("RQ-000763.case:2fb/path") is False
    assert is_valid_request_id("RQ-000764.case:2fc?") is False
    assert is_valid_request_id("RQ-000765.case:2fd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000766.case:2fe\t") is False
    assert is_valid_request_id("RQ-000767_case-2ff") is True
    assert is_valid_request_id("RQ-000768.case:300") is True
    assert is_valid_request_id("RQ-00 0769.case:301") is False
    assert is_valid_request_id("RQ-000770.case:302\nInjected: value") is False
    assert is_valid_request_id("RQ-000771.case:303/path") is False
    assert is_valid_request_id("RQ-000772.case:304?") is False
    assert is_valid_request_id("RQ-000773.case:305" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000774.case:306\t") is False
    assert is_valid_request_id("RQ-000775_case-307") is True
    assert is_valid_request_id("RQ-000776.case:308") is True
    assert is_valid_request_id("RQ-00 0777.case:309") is False
    assert is_valid_request_id("RQ-000778.case:30a\nInjected: value") is False
    assert is_valid_request_id("RQ-000779.case:30b/path") is False
    assert is_valid_request_id("RQ-000780.case:30c?") is False
    assert is_valid_request_id("RQ-000781.case:30d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000782.case:30e\t") is False
    assert is_valid_request_id("RQ-000783_case-30f") is True
    assert is_valid_request_id("RQ-000784.case:310") is True
    assert is_valid_request_id("RQ-00 0785.case:311") is False
    assert is_valid_request_id("RQ-000786.case:312\nInjected: value") is False
    assert is_valid_request_id("RQ-000787.case:313/path") is False
    assert is_valid_request_id("RQ-000788.case:314?") is False
    assert is_valid_request_id("RQ-000789.case:315" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000790.case:316\t") is False
    assert is_valid_request_id("RQ-000791_case-317") is True
    assert is_valid_request_id("RQ-000792.case:318") is True
    assert is_valid_request_id("RQ-00 0793.case:319") is False
    assert is_valid_request_id("RQ-000794.case:31a\nInjected: value") is False
    assert is_valid_request_id("RQ-000795.case:31b/path") is False
    assert is_valid_request_id("RQ-000796.case:31c?") is False
    assert is_valid_request_id("RQ-000797.case:31d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000798.case:31e\t") is False
    assert is_valid_request_id("RQ-000799_case-31f") is True
    assert is_valid_request_id("RQ-000800.case:320") is True
    assert is_valid_request_id("RQ-00 0801.case:321") is False
    assert is_valid_request_id("RQ-000802.case:322\nInjected: value") is False
    assert is_valid_request_id("RQ-000803.case:323/path") is False
    assert is_valid_request_id("RQ-000804.case:324?") is False
    assert is_valid_request_id("RQ-000805.case:325" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000806.case:326\t") is False
    assert is_valid_request_id("RQ-000807_case-327") is True
