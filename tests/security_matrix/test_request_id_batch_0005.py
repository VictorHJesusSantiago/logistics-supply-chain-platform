from logistics.main import is_valid_request_id


def test_request_id_batch_0005():
    assert is_valid_request_id("RQ-00 0505.case:1f9") is False
    assert is_valid_request_id("RQ-000506.case:1fa\nInjected: value") is False
    assert is_valid_request_id("RQ-000507.case:1fb/path") is False
    assert is_valid_request_id("RQ-000508.case:1fc?") is False
    assert is_valid_request_id("RQ-000509.case:1fd" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000510.case:1fe\t") is False
    assert is_valid_request_id("RQ-000511_case-1ff") is True
    assert is_valid_request_id("RQ-000512.case:200") is True
    assert is_valid_request_id("RQ-00 0513.case:201") is False
    assert is_valid_request_id("RQ-000514.case:202\nInjected: value") is False
    assert is_valid_request_id("RQ-000515.case:203/path") is False
    assert is_valid_request_id("RQ-000516.case:204?") is False
    assert is_valid_request_id("RQ-000517.case:205" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000518.case:206\t") is False
    assert is_valid_request_id("RQ-000519_case-207") is True
    assert is_valid_request_id("RQ-000520.case:208") is True
    assert is_valid_request_id("RQ-00 0521.case:209") is False
    assert is_valid_request_id("RQ-000522.case:20a\nInjected: value") is False
    assert is_valid_request_id("RQ-000523.case:20b/path") is False
    assert is_valid_request_id("RQ-000524.case:20c?") is False
    assert is_valid_request_id("RQ-000525.case:20d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000526.case:20e\t") is False
    assert is_valid_request_id("RQ-000527_case-20f") is True
    assert is_valid_request_id("RQ-000528.case:210") is True
    assert is_valid_request_id("RQ-00 0529.case:211") is False
    assert is_valid_request_id("RQ-000530.case:212\nInjected: value") is False
    assert is_valid_request_id("RQ-000531.case:213/path") is False
    assert is_valid_request_id("RQ-000532.case:214?") is False
    assert is_valid_request_id("RQ-000533.case:215" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000534.case:216\t") is False
    assert is_valid_request_id("RQ-000535_case-217") is True
    assert is_valid_request_id("RQ-000536.case:218") is True
    assert is_valid_request_id("RQ-00 0537.case:219") is False
    assert is_valid_request_id("RQ-000538.case:21a\nInjected: value") is False
    assert is_valid_request_id("RQ-000539.case:21b/path") is False
    assert is_valid_request_id("RQ-000540.case:21c?") is False
    assert is_valid_request_id("RQ-000541.case:21d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000542.case:21e\t") is False
    assert is_valid_request_id("RQ-000543_case-21f") is True
    assert is_valid_request_id("RQ-000544.case:220") is True
    assert is_valid_request_id("RQ-00 0545.case:221") is False
    assert is_valid_request_id("RQ-000546.case:222\nInjected: value") is False
    assert is_valid_request_id("RQ-000547.case:223/path") is False
    assert is_valid_request_id("RQ-000548.case:224?") is False
    assert is_valid_request_id("RQ-000549.case:225" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000550.case:226\t") is False
    assert is_valid_request_id("RQ-000551_case-227") is True
    assert is_valid_request_id("RQ-000552.case:228") is True
    assert is_valid_request_id("RQ-00 0553.case:229") is False
    assert is_valid_request_id("RQ-000554.case:22a\nInjected: value") is False
    assert is_valid_request_id("RQ-000555.case:22b/path") is False
    assert is_valid_request_id("RQ-000556.case:22c?") is False
    assert is_valid_request_id("RQ-000557.case:22d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000558.case:22e\t") is False
    assert is_valid_request_id("RQ-000559_case-22f") is True
    assert is_valid_request_id("RQ-000560.case:230") is True
    assert is_valid_request_id("RQ-00 0561.case:231") is False
    assert is_valid_request_id("RQ-000562.case:232\nInjected: value") is False
    assert is_valid_request_id("RQ-000563.case:233/path") is False
    assert is_valid_request_id("RQ-000564.case:234?") is False
    assert is_valid_request_id("RQ-000565.case:235" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000566.case:236\t") is False
    assert is_valid_request_id("RQ-000567_case-237") is True
    assert is_valid_request_id("RQ-000568.case:238") is True
    assert is_valid_request_id("RQ-00 0569.case:239") is False
    assert is_valid_request_id("RQ-000570.case:23a\nInjected: value") is False
    assert is_valid_request_id("RQ-000571.case:23b/path") is False
    assert is_valid_request_id("RQ-000572.case:23c?") is False
    assert is_valid_request_id("RQ-000573.case:23d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000574.case:23e\t") is False
    assert is_valid_request_id("RQ-000575_case-23f") is True
    assert is_valid_request_id("RQ-000576.case:240") is True
    assert is_valid_request_id("RQ-00 0577.case:241") is False
    assert is_valid_request_id("RQ-000578.case:242\nInjected: value") is False
    assert is_valid_request_id("RQ-000579.case:243/path") is False
    assert is_valid_request_id("RQ-000580.case:244?") is False
    assert is_valid_request_id("RQ-000581.case:245" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000582.case:246\t") is False
    assert is_valid_request_id("RQ-000583_case-247") is True
    assert is_valid_request_id("RQ-000584.case:248") is True
    assert is_valid_request_id("RQ-00 0585.case:249") is False
    assert is_valid_request_id("RQ-000586.case:24a\nInjected: value") is False
    assert is_valid_request_id("RQ-000587.case:24b/path") is False
    assert is_valid_request_id("RQ-000588.case:24c?") is False
    assert is_valid_request_id("RQ-000589.case:24d" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000590.case:24e\t") is False
    assert is_valid_request_id("RQ-000591_case-24f") is True
    assert is_valid_request_id("RQ-000592.case:250") is True
    assert is_valid_request_id("RQ-00 0593.case:251") is False
    assert is_valid_request_id("RQ-000594.case:252\nInjected: value") is False
    assert is_valid_request_id("RQ-000595.case:253/path") is False
    assert is_valid_request_id("RQ-000596.case:254?") is False
    assert is_valid_request_id("RQ-000597.case:255" + ("A" * 81)) is False
    assert is_valid_request_id("RQ-000598.case:256\t") is False
    assert is_valid_request_id("RQ-000599_case-257") is True
    assert is_valid_request_id("RQ-000600.case:258") is True
    assert is_valid_request_id("RQ-00 0601.case:259") is False
    assert is_valid_request_id("RQ-000602.case:25a\nInjected: value") is False
    assert is_valid_request_id("RQ-000603.case:25b/path") is False
    assert is_valid_request_id("RQ-000604.case:25c?") is False
    assert is_valid_request_id("RQ-000605.case:25d" + ("A" * 81)) is False
