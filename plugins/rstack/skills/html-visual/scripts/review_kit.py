"""Shared review page kit: one light-mode page with a comment box per section and a Copy for Claude bar.

    import sys; sys.path.insert(0, "<plugin root>/skills/html-visual/scripts")
    from review_kit import render, box, esc, flow, bars, stack, badge, before_after

    body = f"<section><h2>Prompt</h2>...{box('prompt', 'Prompt', 'the full prompt text')}</section>"
    html = render(title="Prompt review", subtitle="Proposed, not built", body=body, store="my-page")

Comments live in the viewer's browser (localStorage). Copy for Claude puts every filled box on the
clipboard as one prompt that names this page and tells the session to apply each comment to the
source, rebuild and reopen. The page is local: open it from disk, don't deploy it.
"""
import html as _html

esc = _html.escape

CSS = """
:root{--bg:#f7f7f4;--card:#fff;--ink:#1d1d1b;--mute:#6b6b66;--line:#dcdcd5;--ok:#17653a;--okbg:#e6f4ea;
--warn:#8a5a00;--warnbg:#fdf1d8;--bad:#9b1c1c;--badbg:#fbe9e9;--info:#1d4f91;--infobg:#e7f0fb;--accent:#2a7}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:15px/1.5 -apple-system,system-ui,"Segoe UI",sans-serif}
main{max-width:1000px;margin:0 auto;padding:24px 16px 150px}
h1{font-size:26px;margin:0 0 4px} h2{font-size:19px;margin:30px 0 10px} h3{font-size:15px;margin:0 0 6px}
.sub{color:var(--mute);font-size:13px;margin:0 0 16px}
.answer{background:var(--card);border:1px solid var(--line);border-left:5px solid var(--accent);border-radius:8px;padding:14px 16px;margin:14px 0 6px}
.answer p{margin:6px 0}
.card{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px;margin:0 0 10px}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:10px}
.cols2{display:grid;grid-template-columns:1fr 1fr;gap:12px} @media(max-width:700px){.cols2{grid-template-columns:1fr}}
.panel{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px}
.panel.before{border-top:4px solid #b9b9b0}.panel.after{border-top:4px solid var(--accent)}
.panel h3{margin-bottom:8px}
.badge{display:inline-block;font-size:12px;font-weight:600;border-radius:10px;padding:1px 9px;margin-right:6px}
.badge.ok{background:var(--okbg);color:var(--ok)}.badge.warn{background:var(--warnbg);color:var(--warn)}
.badge.bad{background:var(--badbg);color:var(--bad)}.badge.info{background:var(--infobg);color:var(--info)}
.badge.mute{background:#ececE6;color:var(--mute)}
.flow{display:flex;flex-wrap:wrap;align-items:stretch;gap:6px;margin:10px 0}
.flow .step{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:8px 10px;min-width:120px;flex:1 1 140px;font-size:13px}
.flow .step b{display:block;font-size:12px;color:var(--mute);text-transform:uppercase;letter-spacing:.03em;margin-bottom:2px}
.flow .step.new{border-color:var(--accent);background:#f3fbf5}
.flow .arrow{align-self:center;color:var(--mute);font-size:18px}
.bars .row{display:grid;grid-template-columns:200px 1fr 70px;gap:8px;align-items:center;margin:4px 0;font-size:13px}
@media(max-width:700px){.bars .row{grid-template-columns:110px 1fr 50px}}
.bars .track{background:#ececE6;border-radius:4px;height:16px;overflow:hidden}
.bars .fill{height:100%;background:var(--accent)} .bars .fill.warn{background:#d9a21b}.bars .fill.mute{background:#a9a9a0}
.bars .n{text-align:right;font-variant-numeric:tabular-nums}
.stack{display:flex;height:30px;border-radius:6px;overflow:hidden;border:1px solid var(--line);margin:8px 0}
.stack div{display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:600;color:#fff;min-width:2px}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:12px;color:var(--mute);margin-bottom:8px}
.legend i{display:inline-block;width:10px;height:10px;border-radius:2px;margin-right:4px}
.rec{color:var(--ok)}.why{color:#444}
.open{border-left:4px solid #d9a21b;background:var(--warnbg);padding:8px 12px;border-radius:6px;margin:6px 0;font-size:14px}
code,pre{font:12px ui-monospace,Menlo,monospace}
pre{background:#fff;border:1px solid var(--line);border-radius:6px;padding:10px;white-space:pre-wrap;word-break:break-word}
a{color:var(--info)}
textarea.c{width:100%;min-height:40px;margin-top:8px;font:13px -apple-system,system-ui;border:1px solid #ccc;border-radius:6px;padding:6px;background:#fff}
textarea.c:not(:placeholder-shown){border-color:var(--accent);background:#f3fbf5}
.barfix{position:fixed;left:0;right:0;bottom:0;background:#1b1b1b;color:#fff;padding:10px 16px;display:flex;gap:10px;align-items:center;z-index:9}
.barfix textarea{flex:1;min-height:40px;border-radius:6px;padding:6px;font:13px -apple-system,system-ui;border:0}
.barfix button{background:#ffd34d;border:0;border-radius:6px;padding:10px 14px;font-weight:700;cursor:pointer}
.barfix .ghost{background:#444;color:#fff;font-weight:400}
"""

JS = """
const STORE = '__STORE__';
let saved = {};
try { saved = JSON.parse(localStorage.getItem(STORE) || '{}'); } catch (e) {}
const fields = [...document.querySelectorAll('textarea.c')];
const drops = [...document.querySelectorAll('input.drop')];
const count = () => { const n = fields.filter(f => f.value.trim()).length + drops.filter(d => d.checked).length;
  document.getElementById('count').textContent = n ? n + ' comment' + (n > 1 ? 's' : '') : ''; };
const persist = () => { try { localStorage.setItem(STORE, JSON.stringify(saved)); } catch (e) {} count(); };
fields.forEach(f => {
  if (saved[f.dataset.key]) f.value = saved[f.dataset.key];
  f.addEventListener('input', () => { saved[f.dataset.key] = f.value; persist(); });
});
drops.forEach(d => {
  if (saved['drop:' + d.dataset.key]) d.checked = true;
  d.addEventListener('change', () => { saved['drop:' + d.dataset.key] = d.checked; persist(); });
});
count();
document.getElementById('copy').onclick = async () => {
  const lines = ['Review comments on "__TITLE__" (__PAGE__).',
    'Apply each comment to the source, rebuild the page with its build script, and reopen it before asking again.', ''];
  fields.filter(f => f.value.trim()).forEach(f => {
    lines.push('- ' + f.dataset.label + ' [' + f.dataset.key + ']');
    if (f.dataset.context) lines.push('  Context: ' + f.dataset.context);
    lines.push('  Reviewer: ' + f.value.trim());
  });
  drops.filter(d => d.checked).forEach(d => lines.push('- DROP: ' + d.dataset.label + ' [' + d.dataset.key + ']'));
  if (lines.length === 3) lines.push('(no comments yet)');
  await navigator.clipboard.writeText(lines.join('\\n'));
  const b = document.getElementById('copy'); b.textContent = 'Copied';
  setTimeout(() => b.textContent = 'Copy for Claude', 1500);
};
let armed = false;
document.getElementById('clear').onclick = (e) => {
  if (!armed) { armed = true; e.target.textContent = 'Press again to clear'; setTimeout(() => { armed = false; e.target.textContent = 'Clear'; }, 2500); return; }
  try { localStorage.removeItem(STORE); } catch (x) {}
  fields.forEach(f => f.value = ''); count(); armed = false; e.target.textContent = 'Clear';
};
document.querySelectorAll('[data-copy]').forEach(btn => btn.onclick = async () => {
  await navigator.clipboard.writeText(document.getElementById(btn.dataset.copy).innerText);
  btn.textContent = 'Copied'; setTimeout(() => btn.textContent = 'Copy', 1500); });
"""


def box(key, label, context=""):
    """One comment box. key is a short unique id, label names the thing, context is a one-line reminder."""
    return (f'<textarea class="c" data-key="{esc(key)}" data-label="{esc(label)}" data-context="{esc(context)}" '
            f'placeholder="Comment on: {esc(label)}"></textarea>')


def drop(key, label):
    """A 'drop this' checkbox. Copy for Claude lists every ticked one as DROP."""
    return (f'<label><input type="checkbox" class="drop" data-key="{esc(key)}" data-label="{esc(label)}"> '
            f'Drop this</label>')


def badge(text, kind="info"):
    return f'<span class="badge {kind}">{esc(text)}</span>'


def flow(steps):
    """steps: list of (label, text) or (label, text, 'new'). Draws boxes joined by arrows."""
    parts = []
    for i, s in enumerate(steps):
        cls = " new" if len(s) > 2 and s[2] == "new" else ""
        parts.append(f'<div class="step{cls}"><b>{esc(s[0])}</b>{s[1]}</div>')
        if i < len(steps) - 1:
            parts.append('<div class="arrow">&#8594;</div>')
    return f'<div class="flow">{"".join(parts)}</div>'


def bars(rows, unit=""):
    """rows: list of (label, value, kind) where kind is '', 'warn' or 'mute'. Biggest bar sets the scale."""
    top = max((r[1] for r in rows), default=1) or 1
    out = []
    for label, val, *kind in rows:
        k = kind[0] if kind else ""
        out.append(f'<div class="row"><div>{esc(label)}</div><div class="track"><div class="fill {k}" '
                   f'style="width:{max(2, 100 * val / top):.1f}%"></div></div><div class="n">{val}{esc(unit)}</div></div>')
    return f'<div class="bars">{"".join(out)}</div>'


def stack(parts):
    """parts: list of (label, value, colour). Draws one stacked bar plus a legend."""
    total = sum(p[1] for p in parts) or 1
    segs = "".join(f'<div style="width:{100 * p[1] / total:.2f}%;background:{p[2]}">{p[1] if p[1] / total > .05 else ""}</div>'
                   for p in parts)
    legend = "".join(f'<span><i style="background:{p[2]}"></i>{esc(p[0])} ({p[1]})</span>' for p in parts)
    return f'<div class="stack">{segs}</div><div class="legend">{legend}</div>'


def before_after(before_html, after_html, before_title="Before", after_title="After"):
    return (f'<div class="cols2"><div class="panel before"><h3>{esc(before_title)}</h3>{before_html}</div>'
            f'<div class="panel after"><h3>{esc(after_title)}</h3>{after_html}</div></div>')


def render(title, subtitle, body, store, page_hint="the page in this session"):
    """Wrap body in the page shell. store is a unique localStorage key, page_hint names the file in the Copy text."""
    js = JS.replace("__STORE__", esc(store)).replace("__TITLE__", title.replace("'", "").replace('"', "")) \
           .replace("__PAGE__", page_hint.replace("'", ""))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>'
            f'<style>{CSS}</style></head><body style="background:#f7f7f4"><main><h1>{esc(title)}</h1>'
            f'<p class="sub">{subtitle}</p>{body}</main>'
            f'<div class="barfix"><textarea class="c" data-key="general" data-label="General notes" data-context="" '
            f'placeholder="General notes for Claude"></textarea><span id="count"></span>'
            f'<button id="copy">Copy for Claude</button><button class="ghost" id="clear">Clear</button></div>'
            f'<script>{js}</script></body></html>')
