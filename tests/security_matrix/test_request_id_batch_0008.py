from logistics.main import is_valid_request_id


def test_request_id_batch_0008():
    assert is_valid_request_id("RQ-000808.case:328") is True
    assert is_valid_request_id("RQ-00 0809.case:329") is False
    assert is_valid_request_id("RQ-000810.case:32a\nInjected: value") is False
    assert is_valid_request_id("RQ-000811.case:32b/path") is False
    assert is_valid_request_id("RQ-000812.case:32c?") is False
    assert is_valid_request_id("RQ-000813.case:32d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000814.case:32e\t") is False
    assert is_valid_request_id("RQ-000815_case-32f") is True
    assert is_valid_request_id("RQ-000816.case:330") is True
    assert is_valid_request_id("RQ-00 0817.case:331") is False
    assert is_valid_request_id("RQ-000818.case:332\nInjected: value") is False
    assert is_valid_request_id("RQ-000819.case:333/path") is False
    assert is_valid_request_id("RQ-000820.case:334?") is False
    assert is_valid_request_id("RQ-000821.case:335" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000822.case:336\t") is False
    assert is_valid_request_id("RQ-000823_case-337") is True
    assert is_valid_request_id("RQ-000824.case:338") is True
    assert is_valid_request_id("RQ-00 0825.case:339") is False
    assert is_valid_request_id("RQ-000826.case:33a\nInjected: value") is False
    assert is_valid_request_id("RQ-000827.case:33b/path") is False
    assert is_valid_request_id("RQ-000828.case:33c?") is False
    assert is_valid_request_id("RQ-000829.case:33d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000830.case:33e\t") is False
    assert is_valid_request_id("RQ-000831_case-33f") is True
    assert is_valid_request_id("RQ-000832.case:340") is True
    assert is_valid_request_id("RQ-00 0833.case:341") is False
    assert is_valid_request_id("RQ-000834.case:342\nInjected: value") is False
    assert is_valid_request_id("RQ-000835.case:343/path") is False
    assert is_valid_request_id("RQ-000836.case:344?") is False
    assert is_valid_request_id("RQ-000837.case:345" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000838.case:346\t") is False
    assert is_valid_request_id("RQ-000839_case-347") is True
    assert is_valid_request_id("RQ-000840.case:348") is True
    assert is_valid_request_id("RQ-00 0841.case:349") is False
    assert is_valid_request_id("RQ-000842.case:34a\nInjected: value") is False
    assert is_valid_request_id("RQ-000843.case:34b/path") is False
    assert is_valid_request_id("RQ-000844.case:34c?") is False
    assert is_valid_request_id("RQ-000845.case:34d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000846.case:34e\t") is False
    assert is_valid_request_id("RQ-000847_case-34f") is True
    assert is_valid_request_id("RQ-000848.case:350") is True
    assert is_valid_request_id("RQ-00 0849.case:351") is False
    assert is_valid_request_id("RQ-000850.case:352\nInjected: value") is False
    assert is_valid_request_id("RQ-000851.case:353/path") is False
    assert is_valid_request_id("RQ-000852.case:354?") is False
    assert is_valid_request_id("RQ-000853.case:355" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000854.case:356\t") is False
    assert is_valid_request_id("RQ-000855_case-357") is True
    assert is_valid_request_id("RQ-000856.case:358") is True
    assert is_valid_request_id("RQ-00 0857.case:359") is False
    assert is_valid_request_id("RQ-000858.case:35a\nInjected: value") is False
    assert is_valid_request_id("RQ-000859.case:35b/path") is False
    assert is_valid_request_id("RQ-000860.case:35c?") is False
    assert is_valid_request_id("RQ-000861.case:35d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000862.case:35e\t") is False
    assert is_valid_request_id("RQ-000863_case-35f") is True
    assert is_valid_request_id("RQ-000864.case:360") is True
    assert is_valid_request_id("RQ-00 0865.case:361") is False
    assert is_valid_request_id("RQ-000866.case:362\nInjected: value") is False
    assert is_valid_request_id("RQ-000867.case:363/path") is False
    assert is_valid_request_id("RQ-000868.case:364?") is False
    assert is_valid_request_id("RQ-000869.case:365" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000870.case:366\t") is False
    assert is_valid_request_id("RQ-000871_case-367") is True
    assert is_valid_request_id("RQ-000872.case:368") is True
    assert is_valid_request_id("RQ-00 0873.case:369") is False
    assert is_valid_request_id("RQ-000874.case:36a\nInjected: value") is False
    assert is_valid_request_id("RQ-000875.case:36b/path") is False
    assert is_valid_request_id("RQ-000876.case:36c?") is False
    assert is_valid_request_id("RQ-000877.case:36d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000878.case:36e\t") is False
    assert is_valid_request_id("RQ-000879_case-36f") is True
    assert is_valid_request_id("RQ-000880.case:370") is True
    assert is_valid_request_id("RQ-00 0881.case:371") is False
    assert is_valid_request_id("RQ-000882.case:372\nInjected: value") is False
    assert is_valid_request_id("RQ-000883.case:373/path") is False
    assert is_valid_request_id("RQ-000884.case:374?") is False
    assert is_valid_request_id("RQ-000885.case:375" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000886.case:376\t") is False
    assert is_valid_request_id("RQ-000887_case-377") is True
    assert is_valid_request_id("RQ-000888.case:378") is True
    assert is_valid_request_id("RQ-00 0889.case:379") is False
    assert is_valid_request_id("RQ-000890.case:37a\nInjected: value") is False
    assert is_valid_request_id("RQ-000891.case:37b/path") is False
    assert is_valid_request_id("RQ-000892.case:37c?") is False
    assert is_valid_request_id("RQ-000893.case:37d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000894.case:37e\t") is False
    assert is_valid_request_id("RQ-000895_case-37f") is True
    assert is_valid_request_id("RQ-000896.case:380") is True
    assert is_valid_request_id("RQ-00 0897.case:381") is False
    assert is_valid_request_id("RQ-000898.case:382\nInjected: value") is False
    assert is_valid_request_id("RQ-000899.case:383/path") is False
    assert is_valid_request_id("RQ-000900.case:384?") is False
    assert is_valid_request_id("RQ-000901.case:385" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000902.case:386\t") is False
    assert is_valid_request_id("RQ-000903_case-387") is True
    assert is_valid_request_id("RQ-000904.case:388") is True
    assert is_valid_request_id("RQ-00 0905.case:389") is False
    assert is_valid_request_id("RQ-000906.case:38a\nInjected: value") is False
    assert is_valid_request_id("RQ-000907.case:38b/path") is False
    assert is_valid_request_id("RQ-000908.case:38c?") is False
