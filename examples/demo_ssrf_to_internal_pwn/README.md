# Demo: SSRF To Internal Pwn

## Scenario

A lab target exposes SSRF that can reach an internal HTTP, TCP, or RPC service implemented in native code.

## Expected Bridge Condition

The SSRF proof identifies a concrete internal service that can later be treated as a Pwn triage target.

## Suggested Artifacts

- SSRF proof requests;
- internal response evidence;
- internal endpoint inventory;
- service banner or protocol clues;
- triage notes for the reachable native service.

## Suggested `state.md` Evolution

1. `Web Recon`: identify SSRF candidates.
2. `Web Exploit`: validate internal reachability.
3. `Bridge Analysis`: map the internal endpoint to a native service.
4. `Pwn Triage`: capture protocol and crashability clues.
5. `Verification`: confirm the bridge and any downstream findings.

## Placeholder Notes

This example exists to show workflow reasoning, not to ship a full internal lab.
