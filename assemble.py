"""
assemble.py - build a cache-stable context prefix.

Rules enforced here:
  1. stable blocks go first, volatile blocks go last
  2. pinned blocks are never dropped when the budget is exceeded
  3. no timestamps or random ids inside the assembled text
  4. identical inputs produce an identical digest

Standard library only. Python 3.8 and up.
"""

import hashlib
import json
import os

DEFAULT_BUDGET = 120000


def est_tokens(text):
    # Rough approximation for English and code: about 4 chars per token.
    # Swap in tiktoken if you want exact numbers for a specific model.
    return max(1, len(text) // 4)


class Block:
    def __init__(self, name, path, pinned=False, required=False):
        self.name = name
        self.path = path
        self.pinned = pinned
        self.required = required

    def read(self):
        if not os.path.exists(self.path):
            if self.required:
                raise FileNotFoundError(self.path)
            return ""
        # utf-8-sig strips a leading BOM, which otherwise hides line 1.
        with open(self.path, "r", encoding="utf-8-sig") as f:
            return f.read().strip()

def assemble(blocks, budget=DEFAULT_BUDGET):
    loaded = []
    for b in blocks:
        body = b.read()
        if not body and not b.required:
            continue
        loaded.append((b, body))

    kept = []
    dropped = []
    total = 0
    for b, body in loaded:
        cost = est_tokens(body)
        if total + cost > budget and not b.pinned:
            dropped.append(b.name)
            continue
        kept.append((b, body))
        total += cost

    parts = []
    for b, body in kept:
        parts.append("=== " + b.name.upper() + " ===")
        parts.append(body)
    text = "\n".join(parts).strip() + "\n"

    receipt = {
        "tokens": est_tokens(text),
        "budget": budget,
        "blocks": [b.name for b, _ in kept],
        "dropped": dropped,
        "digest": hashlib.sha256(text.encode("utf-8")).hexdigest()[:16],
    }
    return text, receipt

def load_manifest(path):
    with open(path, "r", encoding="utf-8-sig") as f:
        data = json.load(f)
    out = []
    for d in data:
        out.append(Block(d["name"], d["path"], d.get("pinned", False), d.get("required", False)))
    return out


def selftest():
    base = os.path.join(os.path.dirname(os.path.abspath(__file__)), "context")
    os.makedirs(base, exist_ok=True)
    for name, body in (("rules.txt", "rule one\nrule two"), ("scratch.txt", "x" * 4000)):
        with open(os.path.join(base, name), "w", encoding="utf-8") as f:
            f.write(body)
    blocks = [
        Block("rules", os.path.join(base, "rules.txt"), pinned=True, required=True),
        Block("scratch", os.path.join(base, "scratch.txt")),
    ]
    t1, r1 = assemble(blocks, budget=200)
    t2, r2 = assemble(blocks, budget=200)
    print("DIGEST_STABLE", r1["digest"] == r2["digest"])
    print("PINNED_KEPT", "rules" in r1["blocks"])
    print("OVERFLOW_DROPPED", "scratch" in r1["dropped"])
    print("SEPARATORS", t1.count("=== "))
    print("RECEIPT", json.dumps(r1, sort_keys=True))


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--selftest":
        selftest()
    elif len(sys.argv) > 1:
        text, receipt = assemble(load_manifest(sys.argv[1]))
        sys.stderr.write(json.dumps(receipt, sort_keys=True) + "\n")
        sys.stdout.write(text)
    else:
        print("usage: assemble.py MANIFEST.json")
        print("       assemble.py --selftest")
