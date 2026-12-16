// The page template's own script, run on small data sets with a document stub: the counts, the withdrawn status,
// the escaping and the rule that the page makes no remote call.
import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import test from 'node:test';
import vm from 'node:vm';

const TEMPLATE = readFileSync(fileURLToPath(new URL('../../templates/index.html', import.meta.url)), 'utf8');
const BLOCK = /<script type="application\/json" id="tracker-data">\n([\s\S]*?)\n<\/script>/;

const item = (name, status) => ({ name, kind: 'experiment', status, note: '', source: 'research_lab/x.md' });
const project = (...phases) => ({
  project: 'Test project',
  updated: '2027-03-01',
  source_plan: 'plan.md',
  phases: phases.map((items, i) => ({ id: `P${i + 1}`, name: `Phase ${i + 1}`, period: '', summary: '', items })),
});

// Run the page's script on `data` (the template's own example when it is absent); return what the page would show.
function render(data) {
  const text = data ? JSON.stringify(data) : BLOCK.exec(TEMPLATE)[1];
  const nodes = new Map();
  const node = (id) => {
    if (!nodes.has(id)) {
      nodes.set(id, {
        textContent: id === 'tracker-data' ? text : '',
        innerHTML: '',
        attributes: {},
        setAttribute(name, value) { this.attributes[name] = value; },
        insertAdjacentHTML(_where, html) { this.innerHTML += html; },
      });
    }
    return nodes.get(id);
  };
  const scripts = [...TEMPLATE.matchAll(/<script>\n([\s\S]*?)<\/script>/g)];
  assert.equal(scripts.length, 1, 'the template holds one plain script');
  vm.runInNewContext(scripts[0][1], { document: { getElementById: node } });
  const steps = node('timeline').innerHTML.split('<li class="step ').slice(1);
  return {
    items: node('items-line').textContent,
    phases: node('phases-line').textContent,
    bar: node('overall-bar').innerHTML,
    label: node('overall-bar').attributes['aria-label'],
    legend: node('legend').innerHTML,
    steps,
    everything: [...nodes].filter(([id]) => id !== 'tracker-data').map(([, n]) => n.textContent + n.innerHTML
      + Object.values(n.attributes).join(' ')).join('\n'),
  };
}

test('the example data renders the counts of the baseline page', () => {
  const page = render();
  assert.equal(page.items, '3 of 6 items done · 1 in progress · 2 to do');
  assert.equal(page.phases, '1 of 3 phases complete');
  assert.equal(page.label, page.items);
  assert.deepEqual(page.steps.map((s) => s.split('"')[0]), ['complete', 'current', 'pending']);
  assert.doesNotMatch(page.everything, /withdrawn/i);
});

test('a withdrawn item is in no total', () => {
  const page = render(project([item('a', 'done'), item('b', 'withdrawn')]));
  assert.equal(page.items, '1 of 1 items done · 0 in progress · 0 to do · 1 withdrawn');
  assert.equal(page.phases, '1 of 1 phases complete');
  assert.match(page.bar, /class="d" style="width:100\.00%"/);
  assert.match(page.steps[0], /^complete"/);
  assert.match(page.steps[0], /<b>1 of 1 done<\/b> · 0 in progress · 0 to do · 1 withdrawn/);
});

test('a withdrawn item is marked by shape, name and text', () => {
  const page = render(project([item('dropped', 'withdrawn'), item('kept', 'todo')]));
  assert.match(page.steps[0], /<li class="item withdrawn-i"><span class="mark withdrawn" aria-hidden="true"><\/span>/);
  assert.match(page.steps[0], /<span class="sr">Withdrawn: <\/span><span class="iname">dropped<\/span>/);
  assert.equal(page.legend.match(/mark withdrawn/g).length, 1);
  assert.match(TEMPLATE, /\.withdrawn-i \.iname\{[^}]*text-decoration:line-through/);
});

test('a phase with only withdrawn items is not started', () => {
  const page = render(project([item('a', 'withdrawn')], []));
  for (const step of page.steps) {
    assert.match(step, /^pending"/);
    assert.match(step, /<span class="state">Not started<\/span>/);
  }
  assert.equal(page.phases, '0 of 2 phases complete');
});

test('values are escaped before they enter the page', () => {
  const data = project([{ ...item('<img src=x onerror=1>', 'done'), note: '"><u>note', kind: "a'<u>b" }]);
  data.project = '<b>name</b>';  // set as text, so it needs no escape
  data.source_plan = '<i>plan</i>';
  const page = render(data);
  assert.doesNotMatch(page.everything, /<img|<i>|<u>/);
  assert.match(page.steps[0], /&lt;img src=x onerror=1&gt;/);
  assert.match(page.steps[0], /&quot;&gt;&lt;u&gt;note/);
});

test('the template makes no remote call', () => {
  for (const pattern of [/<link\b/i, /\ssrc\s*=/i, /@import/i, /url\(\s*["']?https?:/i, /\bfetch\(/]) {
    assert.doesNotMatch(TEMPLATE, pattern);
  }
});

test('the browser finds the character set in the first 1024 bytes', () => {
  assert.ok(TEMPLATE.startsWith('<!DOCTYPE html>\n<!-- science-ultrapowers:project-tracker -->\n'));
  assert.ok(Buffer.from(TEMPLATE, 'utf8').subarray(0, 1024).includes('<meta charset="utf-8">'));
});

test('the color tokens are the standard ones', () => {
  const tokens = {
    bg: '#2b2a33', 'bg-low': '#26262b', surface: '#312f3a', 'surface-2': '#393744', rule: '#46435a', ink: '#ece9f4',
    muted: '#aca8bd', faint: '#8a869c', violet: '#a855f7', 'violet-2': '#8b5cf6', indigo: '#4f6df5', blue: '#3b82f6',
    cyan: '#22d3ee', teal: '#5eead4', lime: '#c6f432',
  };
  for (const [name, value] of Object.entries(tokens)) {
    assert.ok(TEMPLATE.includes(`--${name}:${value};`), `--${name} is ${value}`);
  }
  assert.match(TEMPLATE, /\.current details\{border-color:#5a5677\}/);
  assert.match(TEMPLATE, /\.todo-i \.iname\{color:#d6d2e2\}/);
});
