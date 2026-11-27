import html
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import review_kit as rk  # noqa: E402

esc = html.escape
badge = rk.badge
bars = rk.bars
stack = rk.stack
flow = rk.flow
box = rk.box
before_after = rk.before_after

MAX_OPENING_LINE_WORDS = 25

CSS = rk.CSS + """
main{max-width:860px;padding:20px 16px 170px}
.from{display:flex;align-items:center;gap:10px;margin:4px 0 10px;color:var(--mute);font-size:13px}
.avatar{width:32px;height:32px;border-radius:50%;background:var(--ink);color:#fff;display:flex;align-items:center;justify-content:center;font-weight:700;font-size:14px}
.from b{color:var(--ink)}
h1{font-size:22px;line-height:1.3;margin:0 0 8px}
h2.sec{font-size:15px;text-transform:uppercase;letter-spacing:.05em;color:var(--mute);margin:30px 0 8px}
.opening{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px}
.opening .ln{font-size:17px;line-height:1.4;margin:0 0 6px}
.opening .ln.need{color:var(--info)}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:12px 0 4px}
.chip{border:1px solid var(--line);border-radius:10px;padding:6px 12px;background:#fff;min-width:110px}
.chip b{display:block;font-size:22px;line-height:1.15}
.chip span{display:block;font-size:12px;color:var(--mute)}
.chip.ok{background:var(--okbg);border-color:#9fd3b6}.chip.bad{background:var(--badbg);border-color:#e3a3a3}.chip.mid{background:var(--warnbg);border-color:#e8c27a}
.caveats{margin:10px 0 0;padding:8px 12px 8px 30px;background:#faf8f2;border-radius:8px;font-size:13px;color:var(--mute)}
.caveats li{margin:2px 0}
.caveats .h{margin-left:-18px;list-style:none;font-weight:700;color:var(--ink,#333)}
.ask{background:var(--card);border:1px solid var(--line);border-left:5px solid #d9a21b;border-radius:10px;padding:14px 16px;margin:0 0 12px}
.ask .num{display:inline-flex;width:24px;height:24px;border-radius:50%;background:#d9a21b;color:#fff;font-weight:700;font-size:13px;align-items:center;justify-content:center;margin-right:8px}
.ask h3{font-size:16px;display:flex;align-items:center;margin:0 0 6px}
.ask p{margin:6px 0}
.rec{background:#f3fbf5;border-radius:6px;padding:8px 10px;margin:8px 0;font-size:14px}
.rec b{color:var(--ok)}
.status{background:var(--infobg);color:var(--info);border-radius:6px;padding:6px 10px;margin:8px 0;font-size:13.5px}
.reply{display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;margin-top:10px;font-size:14px}
.reply label{cursor:pointer}
.reply input[type=radio]{margin-right:4px}
figure.vis{margin:12px 0;background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 14px}
figure.vis figcaption{color:var(--mute);font-size:13px;margin-top:8px}
figure.vis figcaption b{color:var(--ink)}
details.fold{background:var(--card);border:1px solid var(--line);border-radius:10px;margin:8px 0;padding:0}
details.fold>summary{cursor:pointer;padding:11px 14px;font-weight:600;font-size:15px;list-style:none;display:flex;justify-content:space-between;gap:10px}
details.fold>summary::-webkit-details-marker{display:none}
details.fold>summary::before{content:"\\25B8";margin-right:8px;color:var(--mute)}
details.fold[open]>summary::before{content:"\\25BE"}
details.fold>summary span.hint{font-weight:400;color:var(--mute);font-size:13px;margin-left:auto}
details.fold>.inner{padding:2px 14px 14px;border-top:1px solid var(--line)}
.chat{display:flex;flex-direction:column;gap:6px;margin:8px 0}
.msg{max-width:88%;padding:8px 11px;border-radius:12px;font-size:14px;overflow-wrap:anywhere;white-space:pre-wrap}
.msg small{display:block;font-size:11px;color:var(--mute);margin-bottom:2px}
.msg.user{align-self:flex-end;background:#dfe9fb}
.msg.bot{align-self:flex-start;background:#eceee9}
.msg.hl{outline:2px solid #d9a21b}
.msg.note{align-self:center;background:transparent;color:var(--mute);font-size:12px;font-style:italic;padding:0}
.chatgap{align-self:center;font-size:12px;color:var(--mute);background:var(--warnbg);border-radius:10px;padding:3px 12px}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:8px 0}
.pair .chat{margin:0}
@media(max-width:700px){.pair{grid-template-columns:1fr}}
.tiles{display:grid;grid-template-columns:repeat(auto-fill,minmax(150px,1fr));gap:6px;margin:8px 0}
.tile{border:1px solid var(--line);border-radius:8px;padding:6px 8px;font-size:12.5px;background:#fff;line-height:1.35}
.tile.ok{background:var(--okbg);border-color:#9fd3b6}.tile.bad{background:var(--warnbg);border-color:#e8c27a}.tile.hand{background:var(--infobg);border-color:#a9c4ec}
.tile b{display:block;font-size:12px;color:var(--mute)}
.crit{border-left:4px solid #e0b0b0;background:var(--badbg);padding:6px 10px;border-radius:6px;margin:6px 0;font-size:13.5px}
.crit.okc{border-color:#9fd3b6;background:var(--okbg)}
.why{color:#444;font-size:13px}
.case{border-top:1px solid var(--line);padding-top:12px;margin-top:14px}
.case h4{margin:0 0 4px;font-size:15px}
.tag{font:12px ui-monospace,Menlo,monospace;color:var(--mute)}
.barfix{z-index:20}
.barfix textarea.c{min-height:36px;height:36px}
.legend i{border-radius:2px}
table.small{border-collapse:collapse;width:100%;font-size:13px}table.small td,table.small th{border-bottom:1px solid var(--line);padding:5px 6px;text-align:left;vertical-align:top}
"""

JS = """
const STORE='__STORE__';
let saved={};
try{saved=JSON.parse(localStorage.getItem(STORE)||'{}')}catch(e){}
const fields=[...document.querySelectorAll('textarea.c')];
const asks=[...document.querySelectorAll('.ask')];
const persist=()=>{try{localStorage.setItem(STORE,JSON.stringify(saved))}catch(e){}refresh()};
const answered=a=>{const r=a.querySelector('input[type=radio]:checked');return r?r.value:''};
function refresh(){
  const done=asks.filter(a=>answered(a)).length;
  const notes=fields.filter(f=>f.value.trim()).length;
  const bits=[];
  if(asks.length)bits.push(done+' of '+asks.length+' asks answered');
  if(notes)bits.push(notes+' note'+(notes>1?'s':''));
  document.getElementById('count').textContent=bits.join(' · ');
}
fields.forEach(f=>{
  if(saved['t:'+f.dataset.key])f.value=saved['t:'+f.dataset.key];
  f.addEventListener('input',()=>{saved['t:'+f.dataset.key]=f.value;persist()});
});
asks.forEach(a=>{
  const key=a.dataset.key;
  const v=saved['r:'+key];
  if(v){const r=a.querySelector('input[value="'+v+'"]');if(r)r.checked=true}
  a.querySelectorAll('input[type=radio]').forEach(r=>r.addEventListener('change',()=>{saved['r:'+key]=r.value;persist()}));
});
refresh();
const LABEL={approve:'GO WITH THE RECOMMENDATION',change:'CHANGE IT',question:'QUESTION'};
document.getElementById('copy').onclick=async()=>{
  const lines=['Review replies on "__TITLE__" (__PAGE__).',
    'Apply each reply to the source, rebuild the page with its build script, and reopen it before asking again.',''];
  let any=false;
  asks.forEach(a=>{
    const v=answered(a);const f=a.querySelector('textarea.c');const txt=f?f.value.trim():'';
    if(!v&&!txt)return;
    any=true;
    lines.push('- ASK: '+a.dataset.label+' ['+a.dataset.key+']');
    lines.push('  Recommendation was: '+a.dataset.rec);
    lines.push('  Reviewer: '+(v?LABEL[v]:'(no choice)')+(txt?' - '+txt:''));
  });
  fields.filter(f=>!f.closest('.ask')&&f.value.trim()).forEach(f=>{
    any=true;
    lines.push('- '+f.dataset.label+' ['+f.dataset.key+']');
    if(f.dataset.context)lines.push('  Context: '+f.dataset.context);
    lines.push('  Reviewer: '+f.value.trim());
  });
  const open=asks.filter(a=>!answered(a)&&!a.querySelector('textarea.c').value.trim()).map(a=>a.dataset.label);
  if(open.length)lines.push('','Not answered yet: '+open.join('; '));
  if(!any)lines.push('(no replies yet)');
  await navigator.clipboard.writeText(lines.join('\\n'));
  const b=document.getElementById('copy');b.textContent='Copied';setTimeout(()=>b.textContent='Copy for Claude',1500);
};
let armed=false;
document.getElementById('clear').onclick=e=>{
  if(!armed){armed=true;e.target.textContent='Press again to clear';setTimeout(()=>{armed=false;e.target.textContent='Clear'},2500);return}
  try{localStorage.removeItem(STORE)}catch(x){}
  fields.forEach(f=>f.value='');
  document.querySelectorAll('input[type=radio]').forEach(r=>r.checked=false);
  saved={};refresh();armed=false;e.target.textContent='Clear';
};
"""

CUT_TEXT = re.compile(r"[^<>\s]{1,40}(?:\.\.\.|…)(?=\s*<)")
TAG = re.compile(r"<[^>]+>")


def paras(*items):
    return "".join(f"<p>{p}</p>" for p in items)


def status(text):
    return f'<div class="status">{text}</div>'


def chips(items):
    return '<div class="chips">' + "".join(
        f'<div class="chip {kind}"><b>{esc(value)}</b><span>{esc(label)}</span></div>' for value, label, kind in items
    ) + "</div>"


def caveats(items):
    return ('<ul class="caveats"><li class="h">Caveats</li>' + "".join(f"<li>{c}</li>" for c in items) + "</ul>") if items else ""


def opening(verdict, why, needs, chip_items, caveat_items):
    for name, line in (("verdict", verdict), ("why", why), ("needs", needs)):
        words = len(TAG.sub("", line).split())
        if words > MAX_OPENING_LINE_WORDS:
            raise SystemExit(f"Opening {name} line is {words} words, keep it under {MAX_OPENING_LINE_WORDS}: {TAG.sub('', line)}")
    return (f'<div class="opening"><p class="ln">{verdict}</p><p class="ln">{why}</p><p class="ln need">{needs}</p>'
            f'{chips(chip_items)}{caveats(caveat_items)}</div>')


def ask(key, number, title, body_html, recommend, why):
    radios = "".join(
        f'<label><input type="radio" name="r-{esc(key)}" value="{v}">{esc(t)}</label>'
        for v, t in (("approve", "Go with the recommendation"), ("change", "Change it"), ("question", "I have a question")))
    field = (f'<textarea class="c" data-key="{esc(key)}" data-label="{esc(title)}" data-context="" '
             f'placeholder="Optional: what to change, or your question"></textarea>')
    return (f'<section class="ask" data-key="{esc(key)}" data-label="{esc(title)}" data-rec="{esc(recommend)}">'
            f'<h3><span class="num">{number}</span>{esc(title)}</h3>{body_html}'
            f'<div class="rec"><b>Recommend:</b> {esc(recommend)}<br><b>Why:</b> {why}</div>'
            f'<div class="reply">{radios}</div>{field}</section>')


def visual(inner, caption):
    return f'<figure class="vis">{inner}<figcaption><b>Look at:</b> {caption}</figcaption></figure>'


def fold(key, title, inner, hint="", open_=False):
    return (f'<details class="fold"{" open" if open_ else ""}><summary>{esc(title)}'
            f'<span class="hint">{esc(hint)}</span></summary><div class="inner">{inner}'
            f'{box(key, title, "")}</div></details>')


def bubble(who, text, highlight=False, label=None):
    cls = "user" if who == "user" else "bot"
    name = label or ("Member" if who == "user" else "Agent")
    return f'<div class="msg {cls}{" hl" if highlight else ""}"><small>{esc(name)}</small>{esc(text)}</div>'


def chat(items):
    return f'<div class="chat">{"".join(items)}</div>'


def gap(text):
    return f'<div class="chatgap">{esc(text)}</div>'


def check_no_cut_text(page):
    visible = re.sub(r"<style.*?</style>|<script.*?</script>", "", page, flags=re.S)
    cut = CUT_TEXT.findall(visible)
    if cut:
        raise SystemExit(f"Cut text found: {cut[:5]}")


def render(title, kicker, body, store, page_hint, sender="Claude"):
    check_no_cut_text(body)
    js = (JS.replace("__STORE__", esc(store)).replace("__TITLE__", title.replace("'", "").replace('"', ""))
          .replace("__PAGE__", page_hint.replace("'", "")))
    return (f'<!doctype html><html lang="en"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width,initial-scale=1"><title>{esc(title)}</title>'
            f'<style>{CSS}</style></head><body style="background:#f7f7f4"><main>'
            f'<div class="from"><div class="avatar">{esc(sender[:1])}</div><div><b>{esc(sender)}</b> &middot; {kicker}</div></div>'
            f'<h1>{esc(title)}</h1>{body}</main>'
            f'<div class="barfix"><textarea class="c" data-key="general" data-label="General notes" data-context="" '
            f'placeholder="General notes for Claude"></textarea><span id="count"></span>'
            f'<button id="copy">Copy for Claude</button><button class="ghost" id="clear">Clear</button></div>'
            f'<script>{js}</script></body></html>')
