const { chromium } = require('playwright-core');
const path = require('path');
const fs = require('fs');
const exportWrites = (writes, name) => {
  for (const w of writes) {
    const dir = path.join(outDir, name, w.c);
    fs.mkdirSync(dir, { recursive: true });
    fs.writeFileSync(path.join(dir, `${w.id}.json`), JSON.stringify({ data: w.data, version: 1 }));
  }
};

const [decisionsPage, labelsPage, outDir, hostilePage] = process.argv.slice(2);
const CHROME = process.env.CHROME_PATH || '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const results = [];
const check = (name, ok, detail) => results.push({ name, ok: !!ok, detail: ok ? '' : detail });

const fakeComments = mode => mode === 'null' ? 'null' : `({
    canSendToClaude: async () => ${JSON.stringify(mode === 'no_session' ? 'no_session' : 'available')},
    anchorFor: async el => ({ path: el.id, x: 0, y: 0 }),
    sendToClaude: async t => {
      ${mode === 'claude_unavailable' ? "throw { code: 'claude_unavailable', message: 'nothing posted' };" : ''}
      ${mode === 'rate_limited' ? "throw { code: 'rate_limited', message: 'slow down' };" : ''}
      window.__sent.push(t); return { threadId: 't1', commentId: 'c1' };
    },
    reply: async (threadId, text) => { window.__replies.push({ threadId, text }); return { commentId: 'c2' }; },
  })`;

const fakeStore = (mode, comments = 'available') => `
  window.__writes = []; window.__copied = null; window.__sent = []; window.__replies = [];
  Object.defineProperty(navigator, 'clipboard', { value: { writeText: async t => { window.__copied = t; } } });
  ${mode === 'none' ? '' : `window.claude = { use: async name => {
    if (name === 'user') return { id: async () => 'u_test', can: async () => true };
    if (name === 'comments') return ${fakeComments(comments)};
    if (name !== 'db') return null;
    return { doc: p => ({ set: async data => {
      ${mode === 'throw' ? "throw new Error('store offline');" : "const [c, id] = p.split('/'); window.__writes.push({ c, id, data });"}
    } }) };
  } };`}`;

async function open(browser, file, width, mode, comments) {
  const page = await browser.newPage({ viewport: { width, height: 860 } });
  const errors = [];
  page.on('pageerror', e => errors.push(e.message));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.addInitScript(fakeStore(mode, comments));
  await page.goto('file://' + path.resolve(file));
  await page.waitForFunction(() => document.querySelector('#hint') && document.querySelector('#hint').textContent.length > 0);
  if (mode !== 'none') await page.waitForSelector('.conn:not(.off)');
  return { page, errors };
}

async function layout(browser, file, label) {
  for (const width of [390, 1280]) {
    const { page, errors } = await open(browser, file, width, 'ok');
    const overflow = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
    const small = await page.evaluate(() => [...document.querySelectorAll('.btns button, .nav button')]
      .filter(b => b.offsetParent && b.getBoundingClientRect().height < 44).length);
    await page.screenshot({ path: path.join(outDir, `${label}-${width}.png`), fullPage: true });
    check(`${label} ${width}px: no script errors`, errors.length === 0, errors.join('; '));
    check(`${label} ${width}px: no sideways scroll`, overflow <= 0, `overflow ${overflow}px`);
    check(`${label} ${width}px: tap targets at least 44px`, small === 0, `${small} small buttons`);
    await page.close();
  }
}

async function decisionsFlow(browser) {
  const { page } = await open(browser, decisionsPage, 390, 'ok');
  check('decisions: note field visible on every item', await page.isVisible('#note'), 'no note field on item 1');
  await page.click('button[data-answer="Yes"]');
  let w = await page.evaluate(() => window.__writes);
  check('decisions: Yes saves answers/1', w.some(x => x.c === 'answers' && x.id === '1' && x.data.answer === 'yes'), JSON.stringify(w));
  await page.click('[data-act="next"]');
  check('decisions: note field visible on item 2', await page.isVisible('#note'), 'no note field on item 2');
  await page.click('button[data-answer="Change"]');
  await page.click('[data-act="next"]');
  const blocked = await page.textContent('.status');
  check('decisions: Change without a note is held', /Change needs a note/.test(blocked) && await page.isVisible('button[data-answer="Change"][aria-pressed="true"]'), blocked);
  await page.fill('#note', 'wait until 27/11');
  await page.click('[data-act="next"]');
  await page.click('[data-act="skip"]');
  await page.click('[data-act="skip"]');
  await page.click('[data-act="send"]');
  w = await page.evaluate(() => window.__writes);
  const sent = w.find(x => x.c === 'rounds' && x.id === 'sent');
  check('decisions: change note saved to answers/2', w.some(x => x.c === 'answers' && x.id === '2' && x.data.answer === 'change' && x.data.note === 'wait until 27/11'), JSON.stringify(w));
  check('decisions: Send writes rounds/sent with answers and comments', sent && /1 yes\. 2 change: wait until 27\/11\. No answer yet: 3, 4\./.test(sent.data.line) && /Comments:\n- 2 \(change\): wait until 27\/11/.test(sent.data.full), JSON.stringify(sent));
  exportWrites(w, 'export-decisions');
  const status = await page.textContent('.status');
  check('decisions: Send confirms it reached Claude and the store', /^Sent to Claude\..*Answers saved to the shared store\.$/.test(status), status);
  const posted = await page.evaluate(() => window.__sent);
  check('decisions: Send posts one comment to Claude, anchored to the Send area, with the full line and every note',
    posted.length === 1 && posted[0].anchor.path === 'sendarea' && posted[0].text === sent.data.full, JSON.stringify(posted));
  await page.click('[data-act="copy"]');
  const copied = await page.evaluate(() => window.__copied);
  check('decisions: Copy all holds the answers line and every comment', /^Answers to the .* review \(25\/11 17:00\): 1 yes\. 2 change: wait until 27\/11\./.test(copied) && /Comments:\n- 2 \(change\): wait until 27\/11$/.test(copied), copied);
  await page.close();
}

async function toEnd(page) {
  await page.click('button[data-answer="Yes"]');
  await page.fill('#note', 'looks good');
  for (let i = 0; i < 4; i++) await page.click('[data-act="skip"]');
}

async function sendFails(browser, label, mode, comments, before, after, saved) {
  const { page } = await open(browser, decisionsPage, 390, mode, comments);
  await toEnd(page);
  await page.waitForFunction(s => document.querySelector('#claude') && document.querySelector('#claude').dataset.state === s,
    comments === 'null' ? 'missing' : comments === 'no_session' ? 'no_session' : 'available');
  const ahead = await page.textContent('#claude');
  const button = await page.textContent('[data-act="send"]');
  if (before) check(`send ${label}: page says before Send that Claude will not get it`, before.test(ahead) && button === 'Save answers', `${button} | ${ahead}`);
  else check(`send ${label}: Send to Claude enabled while available`, button === 'Send to Claude', button);
  await page.click('[data-act="send"]');
  const status = await page.textContent('.status');
  check(`send ${label}: says Claude did not get it and points to Copy all`, new RegExp(`^Claude did not get it: ${after}.*Copy all`).test(status) && saved.test(status), status);
  check(`send ${label}: nothing reached the Claude stand-in`, (await page.evaluate(() => window.__sent.length)) === 0, 'a comment was sent');
  check(`send ${label}: Copy all visible after Send`, await page.isVisible('[data-act="copy"]'), 'no Copy all');
  await page.close();
}

async function longRound(browser) {
  const { page } = await open(browser, decisionsPage, 390, 'ok');
  await page.click('button[data-answer="Yes"]');
  await page.fill('#note', 'é'.repeat(2500));
  await page.click('[data-act="next"]');
  await page.click('button[data-answer="No"]');
  await page.fill('#note', 'n'.repeat(5000));
  await page.click('[data-act="next"]');
  await page.click('[data-act="skip"]');
  await page.click('[data-act="skip"]');
  await page.click('[data-act="send"]');
  const r = await page.evaluate(() => ({ sent: window.__sent, replies: window.__replies, full: copyAllText() }));
  const bytes = t => Buffer.byteLength(t, 'utf8');
  const all = [r.sent[0], ...r.replies].map(x => x.text);
  check('send long round: split into comments under 4 KiB, replies in the same thread, nothing lost',
    r.sent.length === 1 && r.replies.length >= 2 && all.every(t => bytes(t) <= 4096) && r.replies.every(x => x.threadId === 't1') && all.join('').replace(/\n/g, '') === r.full.replace(/\n/g, ''),
    `${r.sent.length} sent, ${r.replies.length} replies, sizes ${all.map(bytes)}`);
  await page.close();
}

async function hostileValues(browser) {
  const { page, errors } = await open(browser, hostilePage, 390, 'ok');
  const first = await page.evaluate(() => ({
    pwned: window.__pwned === 1,
    injected: document.querySelectorAll('#main img, #main script').length,
    links: [...document.querySelectorAll('#main a')].map(a => a.getAttribute('href')),
    text: document.querySelector('#main').textContent,
  }));
  check('hostile: <script> in test counts renders as text', !first.pwned && first.injected === 0 && first.text.includes('<img src=x onerror='), JSON.stringify(first));
  check('hostile: javascript: sample chat url renders no link, label kept', first.links.length === 0 && first.text.includes('hostile sample chat'), JSON.stringify(first.links));
  for (let i = 0; i < 4; i++) await page.click('[data-act="skip"]');
  const end = await page.evaluate(() => ({
    pwned: window.__pwned === 1,
    injected: document.querySelectorAll('#main img, #main script').length,
    receipt: document.querySelector('.receipt').textContent,
  }));
  check('hostile: <script> in a decision number renders as text in the receipt', !end.pwned && end.injected === 0 && end.receipt.includes('<img src=x onerror='), JSON.stringify(end));
  check('hostile: no script errors', errors.length === 0, errors.join('; '));
  await page.close();
}

async function labelsFlow(browser) {
  const { page } = await open(browser, labelsPage, 390, 'ok');
  const qnotes = await page.$$eval('.qnote', els => els.length);
  const questions = await page.$$eval('.vq', els => els.length);
  check('labels: a note on every question', qnotes === questions && questions > 0, `${qnotes} notes for ${questions} questions`);
  check('labels: draft pre-selected', await page.isVisible('button[data-verdict="q1"][data-value="Yes"][aria-pressed="true"]'), 'draft not selected');
  check('labels: Other offered', await page.isVisible('button[data-verdict="q1"][data-value="Other"]'), 'no Other button');
  check('labels: unsure draft marked', await page.isVisible('.vq.unsure'), 'no unsure mark');
  await page.click('button[data-verdict="q1"][data-value="Other"]');
  await page.click('[data-act="agree"]');
  const blocked = await page.textContent('.status');
  check('labels: Other without a note is held', /Other needs a note/.test(blocked), blocked);
  await page.fill('.qnote[data-q="q1"]', 'same intent, title only');
  await page.click('[data-act="agree"]');
  const w = await page.evaluate(() => window.__writes);
  check('labels: Other and its note saved to labels/p1__q1', w.some(x => x.c === 'labels' && x.id === 'p1__q1' && x.data.pair_id === 'p1' && x.data.line === 'q1' && x.data.verdict === 'Other' && x.data.note === 'same intent, title only' && x.data.agreed === false && x.data.labeler === 'u_test'), JSON.stringify(w));
  check('labels: Agree with the rest saves the draft for p1__q2', w.some(x => x.c === 'labels' && x.id === 'p1__q2' && x.data.verdict === 'Yes' && x.data.agreed === true && x.data.how === 'confirmed draft'), JSON.stringify(w));
  const progress = await page.textContent('#progress');
  check('labels: progress counts the item and taps', /^1 of 3 done · 5 verdicts · about 4 taps · 2 so far$/.test(progress), progress);
  await page.click('[data-act="agree"]');
  await page.click('[data-act="agree"]');
  exportWrites(await page.evaluate(() => window.__writes), 'export-labels');
  await page.click('[data-act="copy"]');
  const copied = await page.evaluate(() => window.__copied);
  check('labels: Copy all holds the summary and the note', /3 of 3 items done, 1 drafts changed: p1 q1 Yes to Other/.test(copied) && /- p1 q1 \(Other\): same intent, title only/.test(copied), copied);
  await page.close();
}

(async () => {
  const browser = await chromium.launch({ executablePath: CHROME });
  try {
    await layout(browser, decisionsPage, 'decisions');
    await layout(browser, labelsPage, 'labels');
    await decisionsFlow(browser);
    await sendFails(browser, 'null capability', 'ok', 'null', /Claude will not get them: this page cannot post comments/, 'this page cannot post comments', /Answers saved to the shared store\./);
    await sendFails(browser, 'no_session', 'ok', 'no_session', /Claude will not get them: no Claude session is watching/, 'no Claude session is watching', /Answers saved/);
    await sendFails(browser, 'claude_unavailable', 'ok', 'claude_unavailable', null, 'Claude could not take it, and nothing was posted', /Answers saved/);
    await sendFails(browser, 'rate_limited', 'ok', 'rate_limited', null, 'too many sends', /Answers saved/);
    await sendFails(browser, 'outside Claude', 'none', 'null', /cannot post comments/, 'this page cannot post comments', /not saved to the shared store: this page is not connected/);
    await sendFails(browser, 'store fails', 'throw', 'null', /cannot post comments/, 'this page cannot post comments', /not saved to the shared store: an answer did not save/);
    await longRound(browser);
    await labelsFlow(browser);
    await hostileValues(browser);
  } finally {
    await browser.close();
  }
  for (const r of results) console.log(`${r.ok ? 'PASS' : 'FAIL'}  ${r.name}${r.ok ? '' : '  -> ' + r.detail}`);
  const failed = results.filter(r => !r.ok).length;
  console.log(`${results.length - failed} of ${results.length} checks passed. Screenshots: ${outDir}`);
  process.exit(failed ? 1 : 0);
})();
