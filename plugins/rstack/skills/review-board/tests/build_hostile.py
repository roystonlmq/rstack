import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import review_board as rb

PAYLOAD = '<img src=x onerror="window.__pwned=1"><script>window.__pwned=1</script>'


def hostile(material):
    prepared = rb.prepare(material)
    first = prepared["decisions"][0]
    first["n"] = PAYLOAD
    first["tests"] = {"passed": PAYLOAD, "of": PAYLOAD}
    first["example"] = {"label": "hostile sample chat", "url": "javascript:window.__pwned=1"}
    return rb.render(prepared)


if __name__ == "__main__":
    source, out = map(Path, sys.argv[1:3])
    out.write_text(hostile(json.loads(source.read_text())))
    print(f"built hostile page: {out}")
