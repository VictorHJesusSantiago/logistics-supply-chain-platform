from logistics.main import is_valid_request_id


def test_request_id_batch_0000():
    assert is_valid_request_id("RQ-000000.case:0") is True
    assert is_valid_request_id("RQ-00 0001.case:1") is False
    assert is_valid_request_id("RQ-000002.case:2\nInjected: value") is False
    assert is_valid_request_id("RQ-000003.case:3/path") is False
    assert is_valid_request_id("RQ-000004.case:4?") is False
    assert is_valid_request_id("RQ-000005.case:5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000006.case:6\t") is False
    assert is_valid_request_id("RQ-000007_case-7") is True
    assert is_valid_request_id("RQ-000008.case:8") is True
    assert is_valid_request_id("RQ-00 0009.case:9") is False
    assert is_valid_request_id("RQ-000010.case:a\nInjected: value") is False
    assert is_valid_request_id("RQ-000011.case:b/path") is False
    assert is_valid_request_id("RQ-000012.case:c?") is False
    assert is_valid_request_id("RQ-000013.case:d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000014.case:e\t") is False
    assert is_valid_request_id("RQ-000015_case-f") is True
    assert is_valid_request_id("RQ-000016.case:10") is True
    assert is_valid_request_id("RQ-00 0017.case:11") is False
    assert is_valid_request_id("RQ-000018.case:12\nInjected: value") is False
    assert is_valid_request_id("RQ-000019.case:13/path") is False
    assert is_valid_request_id("RQ-000020.case:14?") is False
    assert is_valid_request_id("RQ-000021.case:15" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000022.case:16\t") is False
    assert is_valid_request_id("RQ-000023_case-17") is True
    assert is_valid_request_id("RQ-000024.case:18") is True
    assert is_valid_request_id("RQ-00 0025.case:19") is False
    assert is_valid_request_id("RQ-000026.case:1a\nInjected: value") is False
    assert is_valid_request_id("RQ-000027.case:1b/path") is False
    assert is_valid_request_id("RQ-000028.case:1c?") is False
    assert is_valid_request_id("RQ-000029.case:1d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000030.case:1e\t") is False
    assert is_valid_request_id("RQ-000031_case-1f") is True
    assert is_valid_request_id("RQ-000032.case:20") is True
    assert is_valid_request_id("RQ-00 0033.case:21") is False
    assert is_valid_request_id("RQ-000034.case:22\nInjected: value") is False
    assert is_valid_request_id("RQ-000035.case:23/path") is False
    assert is_valid_request_id("RQ-000036.case:24?") is False
    assert is_valid_request_id("RQ-000037.case:25" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000038.case:26\t") is False
    assert is_valid_request_id("RQ-000039_case-27") is True
    assert is_valid_request_id("RQ-000040.case:28") is True
    assert is_valid_request_id("RQ-00 0041.case:29") is False
    assert is_valid_request_id("RQ-000042.case:2a\nInjected: value") is False
    assert is_valid_request_id("RQ-000043.case:2b/path") is False
    assert is_valid_request_id("RQ-000044.case:2c?") is False
    assert is_valid_request_id("RQ-000045.case:2d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000046.case:2e\t") is False
    assert is_valid_request_id("RQ-000047_case-2f") is True
    assert is_valid_request_id("RQ-000048.case:30") is True
    assert is_valid_request_id("RQ-00 0049.case:31") is False
    assert is_valid_request_id("RQ-000050.case:32\nInjected: value") is False
    assert is_valid_request_id("RQ-000051.case:33/path") is False
    assert is_valid_request_id("RQ-000052.case:34?") is False
    assert is_valid_request_id("RQ-000053.case:35" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000054.case:36\t") is False
    assert is_valid_request_id("RQ-000055_case-37") is True
    assert is_valid_request_id("RQ-000056.case:38") is True
    assert is_valid_request_id("RQ-00 0057.case:39") is False
    assert is_valid_request_id("RQ-000058.case:3a\nInjected: value") is False
    assert is_valid_request_id("RQ-000059.case:3b/path") is False
    assert is_valid_request_id("RQ-000060.case:3c?") is False
    assert is_valid_request_id("RQ-000061.case:3d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000062.case:3e\t") is False
    assert is_valid_request_id("RQ-000063_case-3f") is True
    assert is_valid_request_id("RQ-000064.case:40") is True
    assert is_valid_request_id("RQ-00 0065.case:41") is False
    assert is_valid_request_id("RQ-000066.case:42\nInjected: value") is False
    assert is_valid_request_id("RQ-000067.case:43/path") is False
    assert is_valid_request_id("RQ-000068.case:44?") is False
    assert is_valid_request_id("RQ-000069.case:45" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000070.case:46\t") is False
    assert is_valid_request_id("RQ-000071_case-47") is True
    assert is_valid_request_id("RQ-000072.case:48") is True
    assert is_valid_request_id("RQ-00 0073.case:49") is False
    assert is_valid_request_id("RQ-000074.case:4a\nInjected: value") is False
    assert is_valid_request_id("RQ-000075.case:4b/path") is False
    assert is_valid_request_id("RQ-000076.case:4c?") is False
    assert is_valid_request_id("RQ-000077.case:4d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000078.case:4e\t") is False
    assert is_valid_request_id("RQ-000079_case-4f") is True
    assert is_valid_request_id("RQ-000080.case:50") is True
    assert is_valid_request_id("RQ-00 0081.case:51") is False
    assert is_valid_request_id("RQ-000082.case:52\nInjected: value") is False
    assert is_valid_request_id("RQ-000083.case:53/path") is False
    assert is_valid_request_id("RQ-000084.case:54?") is False
    assert is_valid_request_id("RQ-000085.case:55" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000086.case:56\t") is False
    assert is_valid_request_id("RQ-000087_case-57") is True
    assert is_valid_request_id("RQ-000088.case:58") is True
    assert is_valid_request_id("RQ-00 0089.case:59") is False
    assert is_valid_request_id("RQ-000090.case:5a\nInjected: value") is False
    assert is_valid_request_id("RQ-000091.case:5b/path") is False
    assert is_valid_request_id("RQ-000092.case:5c?") is False
    assert is_valid_request_id("RQ-000093.case:5d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000094.case:5e\t") is False
    assert is_valid_request_id("RQ-000095_case-5f") is True
    assert is_valid_request_id("RQ-000096.case:60") is True
    assert is_valid_request_id("RQ-00 0097.case:61") is False
    assert is_valid_request_id("RQ-000098.case:62\nInjected: value") is False
    assert is_valid_request_id("RQ-000099.case:63/path") is False
    assert is_valid_request_id("RQ-000100.case:64?") is False
