# Demo: Web RCE To Local Pwn

## Scenario

A lab application exposes a command-injection or debug-console condition that provides limited local execution on the host.

## Expected Bridge Condition

Confirmed Web-side command execution reveals or reaches a local privileged helper, daemon, or SUID-style binary worth triaging.

## Suggested Artifacts

- request/response pair proving the Web-side execution path;
- command output showing local file paths or process names;
- copied binary metadata;
- triage notes and crash artifacts if applicable.

## Suggested `state.md` Evolution

1. `Web Recon`: identify the execution candidate.
2. `Web Exploit`: confirm command execution with minimal proof.
3. `Bridge Analysis`: map execution output to a local binary target.
4. `Pwn Triage`: inspect the binary and protections.
5. `Verification`: document what part of the chain was reproduced.

## Placeholder Notes

This folder is intentionally documentation-only in phase 1.
