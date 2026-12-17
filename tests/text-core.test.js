const test = require('node:test');
const assert = require('node:assert');
const { makeText } = require('../src/text-core.js');
const shell = require('../src/text.json');

test('a key gives its words, with slots filled and numbers written for the language', () => {
  const text = makeText({ shell, strict: true });
  assert.strictEqual(text('status.filtersReset'), 'Filters reset.');
  assert.strictEqual(text('page.loading', { app: 'Marin Zipper' }), 'Loading Marin Zipper…');
  assert.strictEqual(text('page.search.all', { count: 1234 }), 'All 1,234 results');
});

test('the plural form follows count', () => {
  const text = makeText({ shell, strict: true });
  assert.strictEqual(text('status.results', { count: 1 }), '1 result.');
  assert.strictEqual(text('status.results', { count: 3 }), '3 results.');
  const spanish = makeText({ shell: { lang: 'es', text: { 'x.n': { one: '{count} resultado', many: '{count} de resultados', other: '{count} resultados' } } }, strict: true });
  assert.strictEqual(spanish('x.n', { count: 1 }), '1 resultado');
  assert.strictEqual(spanish('x.n', { count: 2 }), '2 resultados');
});

test('an app changes a shell entry only where it is overridable', () => {
  const app = { lang: 'en', text: { 'empty.things': 'Nothing filed yet.', 'status.filtersReset': 'Cleared.', 'page.start': 'Start' } };
  const text = makeText({ shell, app, strict: true });
  assert.strictEqual(text('empty.things', { things: 'x' }), 'Nothing filed yet.');
  assert.strictEqual(text('status.filtersReset'), 'Filters reset.');
  assert.strictEqual(text('page.start'), 'Start');
});

test('an element can sit in a slot', () => {
  const text = makeText({ shell, strict: true });
  const link = { nodeType: 1 };
  assert.deepStrictEqual(text.parts('page.security.contact', { file: link }), ['See ', link, ' for contact details.']);
});

test('an unknown key throws in tests and shows the key in a page', () => {
  assert.throws(() => makeText({ shell, strict: true })('page.nothing'), /page\.nothing/);
  const warn = console.warn;
  console.warn = () => {};
  try {
    assert.strictEqual(makeText({ shell })('page.nothing'), 'page.nothing');
  } finally {
    console.warn = warn;
  }
});
