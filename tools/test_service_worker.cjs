// Run: node --test tools/test_service_worker.cjs
const { test } = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');
const source = fs.readFileSync(path.join(__dirname, '..', 'sw.js'), 'utf8');
const scope = 'https://mixqz.github.io/claw-word-quiz/';
const absolute = value => new URL(typeof value === 'string' ? value : value.url, scope).href;
const html = body => new Response(body, { headers: { 'Content-Type': 'text/html' } });

function harness(network = async () => { throw new Error('offline'); }) {
  const listeners = {};
  const stores = new Map();
  const deleted = [];
  const writes = [];
  const calls = [];
  let skipWaiting = 0;
  let claimed = 0;
  const open = async name => {
    if (!stores.has(name)) stores.set(name, new Map());
    const data = stores.get(name);
    return {
      match: async request => data.get(absolute(request))?.clone(),
      put: async (request, response) => {
        writes.push([name, absolute(request), response.status]);
        data.set(absolute(request), response.clone());
      },
      addAll: async requests => {
        for (const request of requests) data.set(absolute(request), html('precache'));
      },
    };
  };
  const caches = {
    open,
    keys: async () => [...stores.keys()],
    delete: async name => { deleted.push(name); return stores.delete(name); },
    match: async request => {
      for (const name of stores.keys()) {
        const result = await (await open(name)).match(request);
        if (result) return result;
      }
    },
  };
  const context = {
    self: {
      registration: { scope },
      location: { origin: new URL(scope).origin, href: scope + 'sw.js' },
      addEventListener: (name, handler) => { listeners[name] = handler; },
      skipWaiting: async () => { skipWaiting++; },
      clients: { claim: async () => { claimed++; } },
    },
    caches, URL, Request, Response, Headers, Promise,
    fetch: async request => { calls.push(absolute(request)); return network(request); },
  };
  vm.runInNewContext(source, context);
  const cacheName = context.CACHE;
  async function seed(name, key, value) {
    await (await open(name)).put(key, value);
    writes.length = 0;
  }
  async function lifecycle(name) {
    let pending;
    listeners[name]({ waitUntil: promise => { pending = promise; } });
    await pending;
  }
  async function request(url, mode = 'navigate', headers = {}, state) {
    let pending;
    const request = { url: absolute(url), mode, method: 'GET', headers: new Headers(headers) };
    listeners.fetch({ request, respondWith: promise => { pending = promise; if (state) state.intercepted = true; }, waitUntil: () => {} });
    return pending;
  }
  return { cacheName, seed, lifecycle, request, deleted, writes, calls, stores,
    lifecycleCounts: () => ({ skipWaiting, claimed }) };
}

test('activation removes only older quiz caches, never unrelated project storage', async () => {
  const h = harness();
  for (const name of ['mallang-word-quiz-v12', 'unrelated-project-cache', h.cacheName]) {
    await h.seed(name, './index.html', html(name));
  }
  await h.lifecycle('activate');
  assert.deepEqual(h.deleted, ['mallang-word-quiz-v12']);
  assert(h.stores.has('unrelated-project-cache'));
});

test('one revision serves its own cached app shell before network (no mixed revisions)', async () => {
  const h = harness(async () => html('newer html'));
  await h.seed('unrelated-project-cache', './index.html', html('unrelated'));
  await h.seed(h.cacheName, './index.html', html('current'));
  const response = await h.request('./');
  assert.equal(await response.text(), 'current');
  assert.equal(h.calls.length, 0);
});

test('offline can recover from root alias if index.html entry is missing', async () => {
  const h = harness();
  await h.seed(h.cacheName, './', html('root'));
  assert.equal(await (await h.request('./index.html')).text(), 'root');
});

test('failed canonical navigation never poisons cached shell', async () => {
  const h = harness(async () => new Response('missing', { status: 404 }));
  const response = await h.request('./index.html');
  assert.equal(response.status, 404);
  assert.deepEqual(h.writes, []);
});

test('unrelated origin, path and unknown document are not controlled', async () => {
  const h = harness();
  assert.equal(await h.request('https://example.org/'), undefined);
  for (const url of ['https://mixqz.github.io/other/index.html', './missing-page.html']) {
    const state = {};
    await h.request(url, 'navigate', {}, state);
    assert.notEqual(state.intercepted, true);
  }
});

test('cached asset reads cannot pick another revision or another application cache', async () => {
  const h = harness(async () => new Response('network asset'));
  await h.seed('mallang-word-quiz-v12', './math-engine.js', new Response('old'));
  await h.seed(h.cacheName, './math-engine.js', new Response('current'));
  assert.equal(await (await h.request('./math-engine.js', 'cors')).text(), 'current');
});

test('missing offline shell returns an explicit 503 response rather than undefined', async () => {
  const h = harness();
  const response = await h.request('./');
  assert.equal(response.status, 503);
});

test('waiting update does not seize a running quiz session', async () => {
  const h = harness();
  await h.lifecycle('install');
  await h.lifecycle('activate');
  assert.deepEqual(h.lifecycleCounts(), { skipWaiting: 0, claimed: 0 });
});

test('offline audio range seeks return a valid partial response', async () => {
  const h = harness();
  await h.seed(h.cacheName, './en-sprite-e0.mp3', new Response(Uint8Array.from([1,2,3,4,5,6]), { headers: { 'Content-Type': 'audio/mpeg' } }));
  const response = await h.request('./en-sprite-e0.mp3', 'cors', { Range: 'bytes=2-4' });
  assert.equal(response.status, 206);
  assert.equal(response.headers.get('Content-Range'), 'bytes 2-4/6');
  assert.deepEqual([...new Uint8Array(await response.arrayBuffer())], [3,4,5]);
});

test('offline suffix byte ranges and out-of-bounds byte ranges are handled correctly', async () => {
  const h = harness();
  await h.seed(h.cacheName, './en-sprite-e0.mp3', new Response(Uint8Array.from([1,2,3,4,5,6]), { headers: { 'Content-Type': 'audio/mpeg' } }));
  const suffix = await h.request('./en-sprite-e0.mp3', 'cors', { Range: 'bytes=-2' });
  assert.equal(suffix.status, 206);
  assert.equal(suffix.headers.get('Content-Range'), 'bytes 4-5/6');
  assert.deepEqual([...new Uint8Array(await suffix.arrayBuffer())], [5,6]);
  const invalid = await h.request('./en-sprite-e0.mp3', 'cors', { Range: 'bytes=8-10' });
  assert.equal(invalid.status, 416);
  assert.equal(invalid.headers.get('Content-Range'), 'bytes */6');
});

test('network partial audio responses are not inserted as incomplete cache entries', async () => {
  const h = harness(async () => new Response(Uint8Array.from([1,2]), { status: 206, headers: { 'Content-Range': 'bytes 0-1/6' } }));
  const response = await h.request('./en-sprite-e0.mp3', 'cors', {Range: 'bytes=0-1'});
  assert.equal(response.status, 206);
  assert.deepEqual(h.writes, []);
});
