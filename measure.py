"""
measure.py - your real cost per request.

Two modes:
  flat   numbers you read off a billing dashboard
  resp   one API response that reports cache tokens

Nothing here calls an API. It is arithmetic on numbers you already have.
"""

import json
import sys


def per_million(tokens, cost):
    if not tokens:
        return 0.0
    return cost / (tokens / 1000000.0)


def report(requests, tokens, cost):
    r = {}
    r["requests"] = requests
    r["tokens"] = tokens
    r["cost"] = cost
    r["tokens_per_request"] = round(tokens / requests, 1) if requests else 0.0
    r["cost_per_request"] = round(cost / requests, 6) if requests else 0.0
    r["cost_per_million_tokens"] = round(per_million(tokens, cost), 4)
    return r

def add_cache(r, hits, misses):
    total = hits + misses
    r["cache_hit_tokens"] = hits
    r["cache_miss_tokens"] = misses
    r["cache_hit_pct"] = round(100.0 * hits / total, 2) if total else 0.0
    return r


def from_response(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        d = json.load(f)
    u = d.get("usage", d)
    hits = u.get("prompt_cache_hit_tokens")
    misses = u.get("prompt_cache_miss_tokens")
    if hits is None or misses is None:
        raise ValueError("no prompt_cache_hit_tokens or prompt_cache_miss_tokens in this file")
    return int(hits), int(misses)


def parse(argv):
    opts = {}
    i = 1
    while i < len(argv):
        k = argv[i]
        if not k.startswith("--"):
            i += 1
            continue
        if k == "--selftest":
            opts["selftest"] = True
            i += 1
            continue
        if i + 1 < len(argv):
            opts[k[2:]] = argv[i + 1]
            i += 2
        else:
            i += 1
    return opts

def main(argv):
    o = parse(argv)
    if o.get("selftest"):
        a = report(16211, 1300000000, 28.77)
        b = report(465, 66200000, 0.86)
        assert abs(a["tokens_per_request"] - 80192) < 60, a
        assert abs(a["cost_per_million_tokens"] - 0.0221) < 0.001, a
        assert abs(b["tokens_per_request"] - 142365) < 60, b
        assert abs(b["cost_per_million_tokens"] - 0.01299) < 0.001, b
        c = add_cache(report(1, 100, 0.0001), 97, 3)
        assert c["cache_hit_pct"] == 97.0, c
        print("SELFTEST_PASS")
        print("MONTH", json.dumps(a, sort_keys=True))
        print("DAY", json.dumps(b, sort_keys=True))
        print("CACHE", json.dumps(c, sort_keys=True))
        return 0

    req = int(o.get("requests", 0))
    tok = int(o.get("tokens", 0))
    cost = float(o.get("cost", 0))
    if not req or not tok:
        print("usage: measure.py --requests N --tokens N --cost D [--response FILE]")
        print("       measure.py --selftest")
        return 2
    r = report(req, tok, cost)
    if o.get("response"):
        hits, misses = from_response(o["response"])
        r = add_cache(r, hits, misses)
    print(json.dumps(r, sort_keys=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
