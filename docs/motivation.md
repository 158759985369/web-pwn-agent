# Motivation

## Why Web Analysis Alone Is Sometimes Incomplete

A Web finding often tells us only how initial access is achieved.

It may not explain:

- what local component is reached;
- whether a native parser is involved;
- whether an internal service is actually the higher-value target;
- how the final exploit chain should be evidenced and reproduced.

## Why Pwn Analysis Alone Is Sometimes Incomplete

Binary or service triage without the upstream Web context can miss:

- the real exposure path;
- the attacker-controlled input route;
- deployment assumptions;
- reproduction conditions that begin at the application layer.

## Why A Linked Workflow Matters

The linked workflow helps the analyst answer:

- what the Web finding actually exposed;
- why the downstream target is in scope;
- which artifacts prove the handoff from Web to Pwn;
- where confidence is strong and where it remains weak.

That makes the system more useful for teaching, advising, and later research evaluation.
