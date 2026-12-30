from logistics.main import is_valid_request_id


def test_request_id_batch_0001():
    assert is_valid_request_id("RQ-000101.case:65" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000102.case:66\t") is False
    assert is_valid_request_id("RQ-000103_case-67") is True
    assert is_valid_request_id("RQ-000104.case:68") is True
    assert is_valid_request_id("RQ-00 0105.case:69") is False
    assert is_valid_request_id("RQ-000106.case:6a\nInjected: value") is False
    assert is_valid_request_id("RQ-000107.case:6b/path") is False
    assert is_valid_request_id("RQ-000108.case:6c?") is False
    assert is_valid_request_id("RQ-000109.case:6d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000110.case:6e\t") is False
    assert is_valid_request_id("RQ-000111_case-6f") is True
    assert is_valid_request_id("RQ-000112.case:70") is True
    assert is_valid_request_id("RQ-00 0113.case:71") is False
    assert is_valid_request_id("RQ-000114.case:72\nInjected: value") is False
    assert is_valid_request_id("RQ-000115.case:73/path") is False
    assert is_valid_request_id("RQ-000116.case:74?") is False
    assert is_valid_request_id("RQ-000117.case:75" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000118.case:76\t") is False
    assert is_valid_request_id("RQ-000119_case-77") is True
    assert is_valid_request_id("RQ-000120.case:78") is True
    assert is_valid_request_id("RQ-00 0121.case:79") is False
    assert is_valid_request_id("RQ-000122.case:7a\nInjected: value") is False
    assert is_valid_request_id("RQ-000123.case:7b/path") is False
    assert is_valid_request_id("RQ-000124.case:7c?") is False
    assert is_valid_request_id("RQ-000125.case:7d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000126.case:7e\t") is False
    assert is_valid_request_id("RQ-000127_case-7f") is True
    assert is_valid_request_id("RQ-000128.case:80") is True
    assert is_valid_request_id("RQ-00 0129.case:81") is False
    assert is_valid_request_id("RQ-000130.case:82\nInjected: value") is False
    assert is_valid_request_id("RQ-000131.case:83/path") is False
    assert is_valid_request_id("RQ-000132.case:84?") is False
    assert is_valid_request_id("RQ-000133.case:85" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000134.case:86\t") is False
    assert is_valid_request_id("RQ-000135_case-87") is True
    assert is_valid_request_id("RQ-000136.case:88") is True
    assert is_valid_request_id("RQ-00 0137.case:89") is False
    assert is_valid_request_id("RQ-000138.case:8a\nInjected: value") is False
    assert is_valid_request_id("RQ-000139.case:8b/path") is False
    assert is_valid_request_id("RQ-000140.case:8c?") is False
    assert is_valid_request_id("RQ-000141.case:8d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000142.case:8e\t") is False
    assert is_valid_request_id("RQ-000143_case-8f") is True
    assert is_valid_request_id("RQ-000144.case:90") is True
    assert is_valid_request_id("RQ-00 0145.case:91") is False
    assert is_valid_request_id("RQ-000146.case:92\nInjected: value") is False
    assert is_valid_request_id("RQ-000147.case:93/path") is False
    assert is_valid_request_id("RQ-000148.case:94?") is False
    assert is_valid_request_id("RQ-000149.case:95" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000150.case:96\t") is False
    assert is_valid_request_id("RQ-000151_case-97") is True
    assert is_valid_request_id("RQ-000152.case:98") is True
    assert is_valid_request_id("RQ-00 0153.case:99") is False
    assert is_valid_request_id("RQ-000154.case:9a\nInjected: value") is False
    assert is_valid_request_id("RQ-000155.case:9b/path") is False
    assert is_valid_request_id("RQ-000156.case:9c?") is False
    assert is_valid_request_id("RQ-000157.case:9d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000158.case:9e\t") is False
    assert is_valid_request_id("RQ-000159_case-9f") is True
    assert is_valid_request_id("RQ-000160.case:a0") is True
    assert is_valid_request_id("RQ-00 0161.case:a1") is False
    assert is_valid_request_id("RQ-000162.case:a2\nInjected: value") is False
    assert is_valid_request_id("RQ-000163.case:a3/path") is False
    assert is_valid_request_id("RQ-000164.case:a4?") is False
    assert is_valid_request_id("RQ-000165.case:a5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000166.case:a6\t") is False
    assert is_valid_request_id("RQ-000167_case-a7") is True
    assert is_valid_request_id("RQ-000168.case:a8") is True
    assert is_valid_request_id("RQ-00 0169.case:a9") is False
    assert is_valid_request_id("RQ-000170.case:aa\nInjected: value") is False
    assert is_valid_request_id("RQ-000171.case:ab/path") is False
    assert is_valid_request_id("RQ-000172.case:ac?") is False
    assert is_valid_request_id("RQ-000173.case:ad" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000174.case:ae\t") is False
    assert is_valid_request_id("RQ-000175_case-af") is True
    assert is_valid_request_id("RQ-000176.case:b0") is True
    assert is_valid_request_id("RQ-00 0177.case:b1") is False
    assert is_valid_request_id("RQ-000178.case:b2\nInjected: value") is False
    assert is_valid_request_id("RQ-000179.case:b3/path") is False
    assert is_valid_request_id("RQ-000180.case:b4?") is False
    assert is_valid_request_id("RQ-000181.case:b5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000182.case:b6\t") is False
    assert is_valid_request_id("RQ-000183_case-b7") is True
    assert is_valid_request_id("RQ-000184.case:b8") is True
    assert is_valid_request_id("RQ-00 0185.case:b9") is False
    assert is_valid_request_id("RQ-000186.case:ba\nInjected: value") is False
    assert is_valid_request_id("RQ-000187.case:bb/path") is False
    assert is_valid_request_id("RQ-000188.case:bc?") is False
    assert is_valid_request_id("RQ-000189.case:bd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000190.case:be\t") is False
    assert is_valid_request_id("RQ-000191_case-bf") is True
    assert is_valid_request_id("RQ-000192.case:c0") is True
    assert is_valid_request_id("RQ-00 0193.case:c1") is False
    assert is_valid_request_id("RQ-000194.case:c2\nInjected: value") is False
    assert is_valid_request_id("RQ-000195.case:c3/path") is False
    assert is_valid_request_id("RQ-000196.case:c4?") is False
    assert is_valid_request_id("RQ-000197.case:c5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000198.case:c6\t") is False
    assert is_valid_request_id("RQ-000199_case-c7") is True
    assert is_valid_request_id("RQ-000200.case:c8") is True
    assert is_valid_request_id("RQ-00 0201.case:c9") is False
