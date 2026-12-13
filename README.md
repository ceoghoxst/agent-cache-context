# agent-cache-context

A cache-stable memory layout for long-running AI agents.

Not a framework. A shape, plus the arithmetic to prove it worked.

## The claim

I run an AI agent all day with about 142,000 tokens of memory on every
request. It costs under two tenths of a cent per call.

Most people assume that is impossible. It is not. Almost every input
token is a cache hit, because the prefix never changes between calls.

## The numbers

Thirty days, one machine, one agent:

- 28.77 USD total
- 16,211 requests
- 1.3 billion tokens
- 80,192 tokens per request
- 0.001775 USD per request
- 0.0221 USD per million tokens

One full day after a memory change:
- 0.86 USD
- 465 requests
- 66.2 million tokens
- 142,365 tokens per request
- 0.001849 USD per request
- 0.013 USD per million tokens

Read those two blocks together and you learn something. Tokens per
request rose 78 percent. Price per token fell 41 percent. Cost per
request barely moved.

The memory change did not save money. It bought more context for the
same money.

## What this is not

This is one component of a larger system, not the whole thing.

It solves memory cost and context stability. It does not decide whether an
action is allowed. The trust layer that classifies proposed actions, refuses
dangerous ones, and writes a hash-chained receipt for every decision lives
in a separate, currently private codebase. A measured paper on that
component, including its own 55.3 percent false positive rate, is in
progress and will be published here.

If you came looking for the guard, that is the honest status.
## What is in this repo

- RULES.md, the five cache rules
- assemble.py, builds a cache-stable context prefix
- measure.py, your own cost per request from numbers you have
- context/blocks.json, the manifest
- context/, blank template blocks
- BEFORE_AFTER.md, the measurements above, unpacked

## What is not in this repo

The shape is here. The contents are not.

Your memory is yours. Mine is not public and never will be.

## Quick start

    cd agent-cache-context
    python assemble.py context/blocks.json

The assembled text goes to stdout. A JSON receipt goes to stderr.

Keep them apart on purpose. A receipt that travels inside the prompt
carries a digest and a token count, both of which change, and every
change is a cache miss.

## Requirement

Python 3.8 or newer. Standard library only.

## Credit

Built by Deion Smith. The same cache discipline runs inside Kortana,
which is a separate product and not part of this repo.
