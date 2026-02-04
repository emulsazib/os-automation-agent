from tools.terminal_tool import run_terminal_command


def test_run_terminal_command_echo():
    output = run_terminal_command("echo hello")
    assert "hello" in output
