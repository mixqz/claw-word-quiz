// Run: node --test tools/test_math_compare.cjs
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const html = fs.readFileSync(path.join(__dirname, '..', 'index.html'), 'utf8');
const start = html.indexOf('  function cwqMathCalc(');
const end = html.indexOf('  function cwqMathGenFresh(', start);
assert(start >= 0 && end > start);
const math = Object.create(Math);
let state = 27219;
math.random = () => ((state = (state * 1664525 + 1013904223) >>> 0) / 4294967296);
const sandbox = { Math: math, cwqMathClone: q => JSON.parse(JSON.stringify(q)), shuffle: a => a, isFinite };
vm.runInNewContext(html.slice(start, end), sandbox);
const q = (a, op, b, answer) => ({ prompt: a + ' ' + op + ' ' + b + ' = ?', answer,
  explain: { rule: '계산', steps: [] }, choices: [answer], unit: 'test', fmt: 'calc' });

test('comparison prompt produces all three relations with correctly calculated answers', () => {
  const counts = { '<': 0, '=': 0, '>': 0 };
  for (let i=0; i<600; i++) {
    const question = sandbox.cwqMathVariant(q(7, '×', 4, 28), 'compare');
    const comparison = Number(question.prompt.match(/○ (\d+)/)[1]);
    const expected = 28 > comparison ? '>' : 28 < comparison ? '<' : '=';
    assert.equal(question.answer, expected);
    assert.deepEqual([...question.choices].sort(), ['<', '=', '>']);
    counts[question.answer]++;
  }
  for (const ratio of Object.values(counts).map(n => n/600)) assert(ratio > .22 && ratio < .45, JSON.stringify(counts));
});

test('zero-result comparison never offers a negative target', () => {
  for (let i=0; i<100; i++) {
    const question = sandbox.cwqMathVariant(q(3, '−', 3, 0), 'compare');
    assert(question);
    assert(question.answer === '<' || question.answer === '=');
    assert(Number(question.prompt.match(/○ (\d+)/)[1]) >= 0);
  }
});
