# Before and after

Two windows. Neither one is clean, and I say so below.

## Window A: thirty days

A month that contained a memory change partway through.

- 16,211 requests
- 1.3 billion tokens
- 80,192 tokens per request
- 0.0221 USD per million tokens
- 0.001775 USD per request

## Window B: one day after the change

- 465 requests
- 66.2 million tokens
- 142,365 tokens per request
- 0.013 USD per million tokens
- 0.001849 USD per request

## What changed between the two

- Tokens per request: up 78 percent
- Price per token: down 41 percent
- Cost per request: up 4 percent

The two effects nearly cancel. The bill per call is essentially
unchanged. What went up is the amount of memory carried into each call.

## The limitation, stated plainly

These are not comparable samples.

Window A is a month that holds both the old context size and the new
one. Window B is a single day. A month average and a day average are
not the same measurement, and I am not going to pretend they are.

What the data does support is the direction of each change. Context
per call went up. Price per token went down. Cost per call held.

## Why a request can exceed the budget

The assembler budget of 120,000 tokens covers memory blocks only.
A real request also carries conversation history and output. On the
best day the average request was 142,365 tokens, above the memory
budget by design. The gap is the conversation, not the brain.

## The conclusion that matters

Trimming memory would save very little at this point. The expensive
part is not the pinned rules. It is context that grows with every turn
of a long session.

To cut cost from here, cap session length before you cut memory.
