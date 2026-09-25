# Security
The browser, files, generated code, terminal output and web content are untrusted. The LLM never authorizes a tool.
ToolGateway enforces deterministic policy and LangGraph interrupt-based human approval for mutations.
Browser egress blocks loopback/private/link-local/reserved IPs to reduce SSRF. FileTool confines paths to a workspace.
Terminal blocks obvious destructive commands, but **production must execute Terminal in an isolated disposable container
or microVM with seccomp/AppArmor, no host mounts, non-root UID, CPU/memory/pid/time quotas and deny-by-default egress**.
Secrets are injected only into provider workers that need them and never into prompts/checkpoints.
