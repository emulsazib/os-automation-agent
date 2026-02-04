from utils.safety_guardrail import analyze_command_risk, request_user_approval


def test_analyze_command_risk_levels():
    assert analyze_command_risk("ls -la") == "safe"
    assert analyze_command_risk("rm -rf /tmp/test") == "destructive"
    assert analyze_command_risk("echo hi | grep h") == "moderate"


def test_request_user_approval_yes(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "y")
    assert request_user_approval("rm -rf /tmp/test", "destructive") is True


def test_request_user_approval_no(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "n")
    assert request_user_approval("rm -rf /tmp/test", "destructive") is False
