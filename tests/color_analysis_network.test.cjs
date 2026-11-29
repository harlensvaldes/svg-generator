const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const vm = require('node:vm');
const path = require('node:path');

const source = fs.readFileSync(path.join(__dirname, '../studio/static/app.js'), 'utf8');

function loadRequest(fetch) {
  const start = source.indexOf('async function requestColorGroups(');
  const end = source.indexOf('async function analyzeColorGroups(', start);
  assert.ok(start >= 0 && end > start);
  const context = vm.createContext({fetch});
  vm.runInContext(source.slice(start, end), context);
  return context.requestColorGroups;
}

test('network failures explain how to reconnect and retry', async () => {
  const request = loadRequest(async () => {throw new TypeError('Failed to fetch');});
  await assert.rejects(request({}, {}), /servidor.*Studio.*Reintentar/);
});

test('abort stays an abort so cancelled requests do not display errors', async () => {
  const abort = new Error('cancelled');
  abort.name = 'AbortError';
  const request = loadRequest(async () => {throw abort;});
  await assert.rejects(request({}, {}), error => error === abort);
});

test('server error detail remains visible', async () => {
  const request = loadRequest(async () => ({ok:false, json:async () => ({detail:'No hay tinta magenta.'})}));
  await assert.rejects(request({}, {}), /No hay tinta magenta/);
});
