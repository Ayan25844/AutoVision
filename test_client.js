const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const els = {}, calls = [];
function el(id) { return els[id] ||= {value: '', textContent: '', checked: false, previousElementSibling: {}, nextElementSibling: {}, addEventListener(type, fn) { this[type] = fn; }, after(node) { this.inserted = node; }}; }
const values = {from: 60, to: 50, start: 0, end: 1.4, reference: 1, source: 'demo', lat: 28, lon: 77, accuracy: 5, speed: 45, zlat: 28, zlon: 77, radius: 200, limit: 40};
for (const [id, value] of Object.entries(values)) el(id).value = String(value);
const fetch = async (path, options = {}) => {
  calls.push({path, options});
  let data = {records: []};
  if (path === '/api/brake') data = {observed_s: 1.4, reference_s: 1, delta_s: 0.4, delta_percent: 40, status: 'longer'};
  if (path === '/api/zone') data = {state: 'inside', above_limit: true, distance_m: 0, limit_kmh: 40};
  if (path === '/api/explain') data = {explanation: 'Demo explanation'};
  return {ok: true, json: async () => data};
};
const context = {document: {getElementById: el, createElement: () => ({innerHTML: ''})}, location: {hostname: 'localhost', port: '8000', protocol: 'http:'}, fetch, confirm: () => true};
vm.runInNewContext(fs.readFileSync('client.js', 'utf8'), context);
(async () => {
  await new Promise(resolve => setImmediate(resolve));
  const event = {preventDefault() {}, stopImmediatePropagation() {}, submitter: {disabled: false}};
  await el('brake').submit(event);
  assert.equal(el('brakeHeadline').textContent, 'Longer than reference');
  assert.match(el('brakeResult').textContent, /1.40 s vs reference 1.00 s/);
  await el('zone').submit(event);
  assert.equal(el('speedHeadline').textContent, 'Above demo limit');
  await el('aiButton').click();
  assert.equal(calls.filter(c => c.path === '/api/explain').length, 0);
  el('aiConsent').checked = true;
  await el('aiButton').click();
  assert.equal(el('aiResult').textContent, 'Demo explanation');
  const sent = JSON.parse(calls.find(c => c.path === '/api/explain').options.body);
  assert.deepEqual(Object.keys(sent).sort(), ['end_kmh', 'observed_s', 'reference_s', 'start_kmh']);
  await el('clearHistory').click({stopImmediatePropagation() {}});
  assert.ok(calls.some(c => c.path === '/api/history' && c.options.method === 'DELETE'));
  assert.ok(fs.readFileSync('index.html', 'utf8').includes('<script src="client.js"></script>'));
  console.log('Client smoke checks passed');
})().catch(error => { console.error(error); process.exitCode = 1; });
