from genkou_checker.finding import Finding, SEVERITY_CONFIRM, SEVERITY_FIX


def test_severity_names():
    assert SEVERITY_FIX == "修正推奨"
    assert SEVERITY_CONFIRM == "ご確認"


def test_finding_holds_its_fields():
    finding = Finding(0, 1, SEVERITY_FIX, "括弧の対応", "メッセージ")
    assert finding.start == 0
    assert finding.end == 1
    assert finding.severity == "修正推奨"
    assert finding.rule == "括弧の対応"
    assert finding.message == "メッセージ"