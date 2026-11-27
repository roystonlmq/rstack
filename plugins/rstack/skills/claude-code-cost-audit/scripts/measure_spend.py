import json, os, sys, glob, collections, datetime

ROOT = os.path.expanduser("~/.claude/projects")
SINCE = sys.argv[1] if len(sys.argv) > 1 else "2026-09-17"

# $/MTok: input, output, cache read. Writes: 5m = 1.25x input, 1h = 2x input.
PRICE = {
    "claude-opus-5-5": (4, 20, 0.20),
    "claude-opus-5": (5, 25, 0.50),
    "claude-opus-4": (5, 25, 0.50),
    "claude-sonnet-5-5": (2, 10, 0.10),
    "claude-sonnet-5": (2, 10, 0.20),
    "claude-sonnet-4": (3, 15, 0.30),
    "claude-haiku-5-5": (0.10, 0.50, 0.01),
    "claude-haiku-4": (1, 5, 0.10),
    "claude-fable-5-1": (10, 50, 0.25),
    "claude-fable-5": (10, 50, 1.00),
}

def price(model):
    for k in sorted(PRICE, key=len, reverse=True):
        if model and model.startswith(k):
            return PRICE[k]
    return None

def z():
    return collections.Counter()

seen = set()
by_dir = collections.defaultdict(z)
by_model = collections.defaultdict(z)
by_kind = collections.defaultdict(z)
unpriced = collections.Counter()
skills = collections.Counter()
mcp = collections.Counter()
tools = collections.Counter()
first_prefix = []  # (dir, session, prefix tokens) of first main call per session
sub_gaps = collections.Counter()
last_sub_ts = {}

for path in glob.glob(f"{ROOT}/**/*.jsonl", recursive=True):
    d = path[len(ROOT) + 1:].split("/")[0]
    sub = "/subagents/" in path
    sess = os.path.basename(path)
    first = True
    try:
        if os.path.getmtime(path) < datetime.datetime.fromisoformat(SINCE).timestamp():
            continue
        f = open(path, errors="ignore")
    except OSError:
        continue
    for line in f:
        if '"assistant"' not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        ts = o.get("timestamp", "")
        if ts < SINCE:
            continue
        m = o.get("message") or {}
        for c in m.get("content") or []:
            if isinstance(c, dict) and c.get("type") == "tool_use":
                n = c.get("name", "")
                tools[n] += 1
                if n == "Skill":
                    skills[(c.get("input") or {}).get("skill", "?")] += 1
                elif n.startswith("mcp__"):
                    mcp[n.split("__")[1]] += 1
        u = m.get("usage")
        mid = m.get("id")
        if not u or not mid or mid in seen:
            continue
        seen.add(mid)
        model = m.get("model", "")
        p = price(model)
        cc = u.get("cache_creation") or {}
        w1h = cc.get("ephemeral_1h_input_tokens", 0) or 0
        w5m = cc.get("ephemeral_5m_input_tokens", 0) or 0
        wtot = u.get("cache_creation_input_tokens", 0) or 0
        if w1h + w5m < wtot:
            w5m += wtot - w1h - w5m
        r = u.get("cache_read_input_tokens", 0) or 0
        i = u.get("input_tokens", 0) or 0
        out = u.get("output_tokens", 0) or 0
        if p is None:
            if model != "<synthetic>":
                unpriced[model] += 1
            continue
        pin, pout, pr = p
        cost = {
            "write_5m": w5m * pin * 1.25 / 1e6,
            "write_1h": w1h * pin * 2 / 1e6,
            "read": r * pr / 1e6,
            "input": i * pin / 1e6,
            "output": out * pout / 1e6,
        }
        toks = {"write_5m": w5m, "write_1h": w1h, "read": r, "input": i, "output": out}
        kind = "subagent" if sub else "main"
        for bucket in (by_dir[d], by_model[model], by_kind[kind]):
            bucket["calls"] += 1
            for k in cost:
                bucket["$" + k] += cost[k]
                bucket["t" + k] += toks[k]
        if not sub and first:
            first_prefix.append((d, sess, wtot + r + i))
            first = False
        if sub:
            try:
                t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
                key = path
                if key in last_sub_ts:
                    g = t - last_sub_ts[key]
                    sub_gaps["<5m" if g < 300 else "5-60m" if g < 3600 else ">60m"] += 1
                last_sub_ts[key] = t
            except Exception:
                pass

def tot(c):
    return sum(v for k, v in c.items() if k.startswith("$"))

out = {
    "since": SINCE,
    "by_kind": {k: dict(v) for k, v in by_kind.items()},
    "by_model": {k: dict(v) for k, v in by_model.items()},
    "by_dir": sorted(((k, round(tot(v), 2), v["calls"]) for k, v in by_dir.items()), key=lambda x: -x[1]),
    "unpriced": dict(unpriced),
    "skills": skills.most_common(),
    "mcp": mcp.most_common(),
    "top_tools": tools.most_common(40),
    "first_prefix": first_prefix,
    "sub_gaps": dict(sub_gaps),
}
json.dump(out, open(os.environ.get("AUDIT_OUT", "audit.json"), "w"), indent=1)
print("done", len(seen))
