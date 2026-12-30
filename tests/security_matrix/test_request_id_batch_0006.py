from logistics.main import is_valid_request_id


def test_request_id_batch_0006():
    assert is_valid_request_id("RQ-000606.case:25e\t") is False
    assert is_valid_request_id("RQ-000607_case-25f") is True
    assert is_valid_request_id("RQ-000608.case:260") is True
    assert is_valid_request_id("RQ-00 0609.case:261") is False
    assert is_valid_request_id("RQ-000610.case:262\nInjected: value") is False
    assert is_valid_request_id("RQ-000611.case:263/path") is False
    assert is_valid_request_id("RQ-000612.case:264?") is False
    assert is_valid_request_id("RQ-000613.case:265" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000614.case:266\t") is False
    assert is_valid_request_id("RQ-000615_case-267") is True
    assert is_valid_request_id("RQ-000616.case:268") is True
    assert is_valid_request_id("RQ-00 0617.case:269") is False
    assert is_valid_request_id("RQ-000618.case:26a\nInjected: value") is False
    assert is_valid_request_id("RQ-000619.case:26b/path") is False
    assert is_valid_request_id("RQ-000620.case:26c?") is False
    assert is_valid_request_id("RQ-000621.case:26d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000622.case:26e\t") is False
    assert is_valid_request_id("RQ-000623_case-26f") is True
    assert is_valid_request_id("RQ-000624.case:270") is True
    assert is_valid_request_id("RQ-00 0625.case:271") is False
    assert is_valid_request_id("RQ-000626.case:272\nInjected: value") is False
    assert is_valid_request_id("RQ-000627.case:273/path") is False
    assert is_valid_request_id("RQ-000628.case:274?") is False
    assert is_valid_request_id("RQ-000629.case:275" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000630.case:276\t") is False
    assert is_valid_request_id("RQ-000631_case-277") is True
    assert is_valid_request_id("RQ-000632.case:278") is True
    assert is_valid_request_id("RQ-00 0633.case:279") is False
    assert is_valid_request_id("RQ-000634.case:27a\nInjected: value") is False
    assert is_valid_request_id("RQ-000635.case:27b/path") is False
    assert is_valid_request_id("RQ-000636.case:27c?") is False
    assert is_valid_request_id("RQ-000637.case:27d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000638.case:27e\t") is False
    assert is_valid_request_id("RQ-000639_case-27f") is True
    assert is_valid_request_id("RQ-000640.case:280") is True
    assert is_valid_request_id("RQ-00 0641.case:281") is False
    assert is_valid_request_id("RQ-000642.case:282\nInjected: value") is False
    assert is_valid_request_id("RQ-000643.case:283/path") is False
    assert is_valid_request_id("RQ-000644.case:284?") is False
    assert is_valid_request_id("RQ-000645.case:285" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000646.case:286\t") is False
    assert is_valid_request_id("RQ-000647_case-287") is True
    assert is_valid_request_id("RQ-000648.case:288") is True
    assert is_valid_request_id("RQ-00 0649.case:289") is False
    assert is_valid_request_id("RQ-000650.case:28a\nInjected: value") is False
    assert is_valid_request_id("RQ-000651.case:28b/path") is False
    assert is_valid_request_id("RQ-000652.case:28c?") is False
    assert is_valid_request_id("RQ-000653.case:28d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000654.case:28e\t") is False
    assert is_valid_request_id("RQ-000655_case-28f") is True
    assert is_valid_request_id("RQ-000656.case:290") is True
    assert is_valid_request_id("RQ-00 0657.case:291") is False
    assert is_valid_request_id("RQ-000658.case:292\nInjected: value") is False
    assert is_valid_request_id("RQ-000659.case:293/path") is False
    assert is_valid_request_id("RQ-000660.case:294?") is False
    assert is_valid_request_id("RQ-000661.case:295" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000662.case:296\t") is False
    assert is_valid_request_id("RQ-000663_case-297") is True
    assert is_valid_request_id("RQ-000664.case:298") is True
    assert is_valid_request_id("RQ-00 0665.case:299") is False
    assert is_valid_request_id("RQ-000666.case:29a\nInjected: value") is False
    assert is_valid_request_id("RQ-000667.case:29b/path") is False
    assert is_valid_request_id("RQ-000668.case:29c?") is False
    assert is_valid_request_id("RQ-000669.case:29d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000670.case:29e\t") is False
    assert is_valid_request_id("RQ-000671_case-29f") is True
    assert is_valid_request_id("RQ-000672.case:2a0") is True
    assert is_valid_request_id("RQ-00 0673.case:2a1") is False
    assert is_valid_request_id("RQ-000674.case:2a2\nInjected: value") is False
    assert is_valid_request_id("RQ-000675.case:2a3/path") is False
    assert is_valid_request_id("RQ-000676.case:2a4?") is False
    assert is_valid_request_id("RQ-000677.case:2a5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000678.case:2a6\t") is False
    assert is_valid_request_id("RQ-000679_case-2a7") is True
    assert is_valid_request_id("RQ-000680.case:2a8") is True
    assert is_valid_request_id("RQ-00 0681.case:2a9") is False
    assert is_valid_request_id("RQ-000682.case:2aa\nInjected: value") is False
    assert is_valid_request_id("RQ-000683.case:2ab/path") is False
    assert is_valid_request_id("RQ-000684.case:2ac?") is False
    assert is_valid_request_id("RQ-000685.case:2ad" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000686.case:2ae\t") is False
    assert is_valid_request_id("RQ-000687_case-2af") is True
    assert is_valid_request_id("RQ-000688.case:2b0") is True
    assert is_valid_request_id("RQ-00 0689.case:2b1") is False
    assert is_valid_request_id("RQ-000690.case:2b2\nInjected: value") is False
    assert is_valid_request_id("RQ-000691.case:2b3/path") is False
    assert is_valid_request_id("RQ-000692.case:2b4?") is False
    assert is_valid_request_id("RQ-000693.case:2b5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000694.case:2b6\t") is False
    assert is_valid_request_id("RQ-000695_case-2b7") is True
    assert is_valid_request_id("RQ-000696.case:2b8") is True
    assert is_valid_request_id("RQ-00 0697.case:2b9") is False
    assert is_valid_request_id("RQ-000698.case:2ba\nInjected: value") is False
    assert is_valid_request_id("RQ-000699.case:2bb/path") is False
    assert is_valid_request_id("RQ-000700.case:2bc?") is False
    assert is_valid_request_id("RQ-000701.case:2bd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000702.case:2be\t") is False
    assert is_valid_request_id("RQ-000703_case-2bf") is True
    assert is_valid_request_id("RQ-000704.case:2c0") is True
    assert is_valid_request_id("RQ-00 0705.case:2c1") is False
    assert is_valid_request_id("RQ-000706.case:2c2\nInjected: value") is False
