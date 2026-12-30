from logistics.main import is_valid_request_id


def test_request_id_batch_0009():
    assert is_valid_request_id("RQ-000909.case:38d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000910.case:38e\t") is False
    assert is_valid_request_id("RQ-000911_case-38f") is True
    assert is_valid_request_id("RQ-000912.case:390") is True
    assert is_valid_request_id("RQ-00 0913.case:391") is False
    assert is_valid_request_id("RQ-000914.case:392\nInjected: value") is False
    assert is_valid_request_id("RQ-000915.case:393/path") is False
    assert is_valid_request_id("RQ-000916.case:394?") is False
    assert is_valid_request_id("RQ-000917.case:395" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000918.case:396\t") is False
    assert is_valid_request_id("RQ-000919_case-397") is True
    assert is_valid_request_id("RQ-000920.case:398") is True
    assert is_valid_request_id("RQ-00 0921.case:399") is False
    assert is_valid_request_id("RQ-000922.case:39a\nInjected: value") is False
    assert is_valid_request_id("RQ-000923.case:39b/path") is False
    assert is_valid_request_id("RQ-000924.case:39c?") is False
    assert is_valid_request_id("RQ-000925.case:39d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000926.case:39e\t") is False
    assert is_valid_request_id("RQ-000927_case-39f") is True
    assert is_valid_request_id("RQ-000928.case:3a0") is True
    assert is_valid_request_id("RQ-00 0929.case:3a1") is False
    assert is_valid_request_id("RQ-000930.case:3a2\nInjected: value") is False
    assert is_valid_request_id("RQ-000931.case:3a3/path") is False
    assert is_valid_request_id("RQ-000932.case:3a4?") is False
    assert is_valid_request_id("RQ-000933.case:3a5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000934.case:3a6\t") is False
    assert is_valid_request_id("RQ-000935_case-3a7") is True
    assert is_valid_request_id("RQ-000936.case:3a8") is True
    assert is_valid_request_id("RQ-00 0937.case:3a9") is False
    assert is_valid_request_id("RQ-000938.case:3aa\nInjected: value") is False
    assert is_valid_request_id("RQ-000939.case:3ab/path") is False
    assert is_valid_request_id("RQ-000940.case:3ac?") is False
    assert is_valid_request_id("RQ-000941.case:3ad" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000942.case:3ae\t") is False
    assert is_valid_request_id("RQ-000943_case-3af") is True
    assert is_valid_request_id("RQ-000944.case:3b0") is True
    assert is_valid_request_id("RQ-00 0945.case:3b1") is False
    assert is_valid_request_id("RQ-000946.case:3b2\nInjected: value") is False
    assert is_valid_request_id("RQ-000947.case:3b3/path") is False
    assert is_valid_request_id("RQ-000948.case:3b4?") is False
    assert is_valid_request_id("RQ-000949.case:3b5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000950.case:3b6\t") is False
    assert is_valid_request_id("RQ-000951_case-3b7") is True
    assert is_valid_request_id("RQ-000952.case:3b8") is True
    assert is_valid_request_id("RQ-00 0953.case:3b9") is False
    assert is_valid_request_id("RQ-000954.case:3ba\nInjected: value") is False
    assert is_valid_request_id("RQ-000955.case:3bb/path") is False
    assert is_valid_request_id("RQ-000956.case:3bc?") is False
    assert is_valid_request_id("RQ-000957.case:3bd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000958.case:3be\t") is False
    assert is_valid_request_id("RQ-000959_case-3bf") is True
    assert is_valid_request_id("RQ-000960.case:3c0") is True
    assert is_valid_request_id("RQ-00 0961.case:3c1") is False
    assert is_valid_request_id("RQ-000962.case:3c2\nInjected: value") is False
    assert is_valid_request_id("RQ-000963.case:3c3/path") is False
    assert is_valid_request_id("RQ-000964.case:3c4?") is False
    assert is_valid_request_id("RQ-000965.case:3c5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000966.case:3c6\t") is False
    assert is_valid_request_id("RQ-000967_case-3c7") is True
    assert is_valid_request_id("RQ-000968.case:3c8") is True
    assert is_valid_request_id("RQ-00 0969.case:3c9") is False
    assert is_valid_request_id("RQ-000970.case:3ca\nInjected: value") is False
    assert is_valid_request_id("RQ-000971.case:3cb/path") is False
    assert is_valid_request_id("RQ-000972.case:3cc?") is False
    assert is_valid_request_id("RQ-000973.case:3cd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000974.case:3ce\t") is False
    assert is_valid_request_id("RQ-000975_case-3cf") is True
    assert is_valid_request_id("RQ-000976.case:3d0") is True
    assert is_valid_request_id("RQ-00 0977.case:3d1") is False
    assert is_valid_request_id("RQ-000978.case:3d2\nInjected: value") is False
    assert is_valid_request_id("RQ-000979.case:3d3/path") is False
    assert is_valid_request_id("RQ-000980.case:3d4?") is False
    assert is_valid_request_id("RQ-000981.case:3d5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000982.case:3d6\t") is False
    assert is_valid_request_id("RQ-000983_case-3d7") is True
    assert is_valid_request_id("RQ-000984.case:3d8") is True
    assert is_valid_request_id("RQ-00 0985.case:3d9") is False
    assert is_valid_request_id("RQ-000986.case:3da\nInjected: value") is False
    assert is_valid_request_id("RQ-000987.case:3db/path") is False
    assert is_valid_request_id("RQ-000988.case:3dc?") is False
    assert is_valid_request_id("RQ-000989.case:3dd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000990.case:3de\t") is False
    assert is_valid_request_id("RQ-000991_case-3df") is True
    assert is_valid_request_id("RQ-000992.case:3e0") is True
    assert is_valid_request_id("RQ-00 0993.case:3e1") is False
    assert is_valid_request_id("RQ-000994.case:3e2\nInjected: value") is False
    assert is_valid_request_id("RQ-000995.case:3e3/path") is False
    assert is_valid_request_id("RQ-000996.case:3e4?") is False
    assert is_valid_request_id("RQ-000997.case:3e5" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000998.case:3e6\t") is False
    assert is_valid_request_id("RQ-000999_case-3e7") is True
    assert is_valid_request_id("RQ-001000.case:3e8") is True
    assert is_valid_request_id("RQ-00 1001.case:3e9") is False
    assert is_valid_request_id("RQ-001002.case:3ea\nInjected: value") is False
    assert is_valid_request_id("RQ-001003.case:3eb/path") is False
    assert is_valid_request_id("RQ-001004.case:3ec?") is False
    assert is_valid_request_id("RQ-001005.case:3ed" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-001006.case:3ee\t") is False
    assert is_valid_request_id("RQ-001007_case-3ef") is True
    assert is_valid_request_id("RQ-001008.case:3f0") is True
    assert is_valid_request_id("RQ-00 1009.case:3f1") is False
