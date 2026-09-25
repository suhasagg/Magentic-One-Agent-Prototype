from magentic.security.policy import Policy
def test_private_url_blocked():assert not Policy().validate_url("http://127.0.0.1/x")
def test_dangerous_shell_denied():assert not Policy().tool("terminal.exec",{"command":"rm -rf /"}).allow
