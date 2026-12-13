# The Cache Rules

Measured on one machine running an AI agent all day.
Not a benchmark. A billing dashboard.

## The numbers

- 30 days: 28.77 USD, 16,211 requests, 1.3 billion tokens
- Best full day: 0.86 USD, 465 requests, 66.2 million tokens
- Average tokens per request that day: 142,000
- Blended rate that day: about 0.013 USD per million tokens

## Why it is that cheap

Almost every input token is a cache hit. The model reads the same
prefix hundreds of times a day and only pays full price once.

## The five rules

1. Stable context first, volatile context last.
   Cache matching walks forward from the start. The first changed
   token invalidates everything after it.

2. Never edit the system prompt mid session.
   Every edit invalidates the prefix. You pay full price until the
   cache rebuilds.

3. Append to history, never mutate it.
   Editing a message in the middle rewrites the prefix.

4. Never reorder blocks.
   The same tokens in a different order are a different prefix.

5. Keep every stable block byte identical between calls.
   A timestamp, a random id, or a reordered key in a JSON dump is a
   cache miss you cannot see.

## What is not in this repo

The shape is here. The contents are not.
This teaches the arrangement. Your memory stays yours.
