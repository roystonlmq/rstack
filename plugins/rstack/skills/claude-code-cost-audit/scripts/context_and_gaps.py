import json, os, glob, collections, datetime

ROOT = os.path.expanduser("~/.claude/projects")
SINCE = __import__("sys").argv[1] if len(__import__("sys").argv) > 1 else "2026-09-17"
cut = datetime.datetime.fromisoformat(SINCE).timestamp()

seen = set()
ctx = collections.Counter()  # main-call context size bands
ctx_read_tok = collections.Counter()
gaps = collections.Counter()
rebuild = collections.Counter()  # non-first main calls writing >20k, keyed by gap band
rebuild_tok = collections.Counter()
append_1h = 0
sess_calls = []
models_per_sess = collections.Counter()

def band(n):
    for b in (50e3, 100e3, 200e3, 400e3, 700e3):
        if n < b:
            return f"<{int(b/1e3)}k"
    return ">=700k"

def gband(g):
    return "<5m" if g < 300 else "5-60m" if g < 3600 else ">60m"

for path in glob.glob(f"{ROOT}/*/*.jsonl"):
    if os.path.getmtime(path) < cut:
        continue
    last = None
    n = 0
    models = set()
    for line in open(path, errors="ignore"):
        if '"assistant"' not in line or '"usage"' not in line:
            continue
        try:
            o = json.loads(line)
        except Exception:
            continue
        ts = o.get("timestamp", "")
        if ts < SINCE:
            continue
        m = o.get("message") or {}
        u, mid = m.get("usage"), m.get("id")
        if not u or not mid or mid in seen or m.get("model") == "<synthetic>":
            continue
        seen.add(mid)
        models.add(m.get("model"))
        w = u.get("cache_creation_input_tokens", 0) or 0
        r = u.get("cache_read_input_tokens", 0) or 0
        total = w + r + (u.get("input_tokens", 0) or 0)
        ctx[band(total)] += 1
        ctx_read_tok[band(total)] += r
        t = datetime.datetime.fromisoformat(ts.replace("Z", "+00:00")).timestamp()
        if last is not None:
            g = t - last
            gaps[gband(g)] += 1
            if w > 20000:
                rebuild[gband(g)] += 1
                rebuild_tok[gband(g)] += w
        last = t
        n += 1
    if n:
        sess_calls.append(n)
        models_per_sess[len(models)] += 1

sess_calls.sort()
print("ctx bands (calls):", dict(sorted(ctx.items())))
print("ctx bands (read Mtok):", {k: round(v / 1e6) for k, v in sorted(ctx_read_tok.items())})
print("main gaps:", dict(gaps))
print("rebuilds >20k write by gap:", dict(rebuild), {k: round(v / 1e6, 1) for k, v in rebuild_tok.items()})
print("sessions:", len(sess_calls), "median calls", sess_calls[len(sess_calls) // 2], "p90", sess_calls[9 * len(sess_calls) // 10], "max", sess_calls[-1])
print("models per session:", dict(models_per_sess))
