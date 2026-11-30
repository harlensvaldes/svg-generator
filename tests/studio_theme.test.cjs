const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const {STORAGE_KEY, resolveTheme, createController, bootstrap} = require('../studio/static/studio-theme.js');

function storage(initial = null) {
  let value = initial;
  return {getItem(key) { assert.equal(key, STORAGE_KEY); return value; },
    setItem(key, next) { assert.equal(key, STORAGE_KEY); value = next; }, get value() { return value; }};
}
function media(matches) {
  const handlers = new Set();
  return {matches, addEventListener(type, fn) { assert.equal(type, 'change'); handlers.add(fn); },
    removeEventListener(type, fn) { handlers.delete(fn); },
    change(value) { this.matches = value; for (const fn of handlers) fn({matches:value}); },
    get listenerCount() { return handlers.size; }};
}
function button(choice) {
  const handlers = new Map();
  return {dataset:{themeChoice:choice}, attrs:{}, tabIndex:0, focusCount:0,
    setAttribute(key, value) { this.attrs[key] = value; },
    addEventListener(type, handler) { handlers.set(type, handler); },
    removeEventListener(type, handler) { if (handlers.get(type) === handler) handlers.delete(type); },
    focus() { this.focusCount++; }, click() { handlers.get('click')?.({}); },
    key(key) { let prevented = false; handlers.get('keydown')?.({key, preventDefault() { prevented = true; }}); return prevented; }};
}
function setup(initial, dark = false) {
  const store = storage(initial), query = media(dark), root = {dataset:{}, style:{}};
  const controller = createController({documentElement:root, storage:store, mediaQuery:query});
  return {store, query, root, controller};
}

test('a saved explicit theme overrides the system preference', () => {
  assert.equal(resolveTheme(storage('light'), true), 'light');
  assert.equal(resolveTheme(storage('dark'), false), 'dark');
});
test('first use and malformed preferences follow the system without writing storage', () => {
  for (const initial of [null, '', 'LIGHT', '{invalid}', 'system']) {
    const {root, store} = setup(initial, true);
    assert.equal(root.dataset.theme, 'dark');
    assert.equal(root.style.colorScheme, 'dark');
    assert.equal(store.value, initial);
    assert.equal(resolveTheme(storage(initial), false), 'light');
  }
});
test('the system is followed live until an explicit selection', () => {
  const {root, query, controller, store} = setup(null, false);
  query.change(true);
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(store.value, null);
  controller.setTheme('light');
  query.change(true);
  assert.equal(root.dataset.theme, 'light');
  assert.equal(store.value, 'light');
});
test('selection updates both buttons, roving focus and persistence', () => {
  const {root, controller, store} = setup(null, false), buttons = [button('light'), button('dark')];
  controller.connect(buttons);
  assert.equal(buttons[0].attrs['aria-pressed'], 'true');
  assert.equal(buttons[1].tabIndex, -1);
  buttons[1].click();
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(buttons[0].attrs['aria-pressed'], 'false');
  assert.equal(buttons[1].attrs['aria-pressed'], 'true');
  assert.equal(buttons[1].tabIndex, 0);
  assert.equal(store.value, 'dark');
  assert.equal(resolveTheme(store, false), 'dark');
});
test('arrow, home and end keys select and focus themes without scrolling', () => {
  const {controller, root} = setup('light', false), buttons = [button('light'), button('dark')];
  controller.connect(buttons);
  assert.equal(buttons[0].key('ArrowRight'), true);
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(buttons[1].focusCount, 1);
  buttons[1].key('Home');
  assert.equal(root.dataset.theme, 'light');
  buttons[0].key('End');
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(buttons[1].key('Escape'), false);
});
test('a blocked store does not prevent selection or make the system overwrite it', () => {
  const blocked = {getItem() { throw Error('blocked'); }, setItem() { throw Error('blocked'); }};
  const root = {dataset:{}, style:{}}, query = media(true);
  const controller = createController({documentElement:root, storage:blocked, mediaQuery:query});
  assert.equal(root.dataset.theme, 'dark');
  assert.doesNotThrow(() => controller.setTheme('light'));
  query.change(true);
  assert.equal(root.dataset.theme, 'light');
});
test('invalid choices do not modify the current preference', () => {
  const {controller, root, store} = setup('dark', false);
  assert.equal(controller.setTheme('sepia'), false);
  assert.equal(root.dataset.theme, 'dark');
  assert.equal(store.value, 'dark');
});
test('reconnecting controls and destroying do not leave duplicate events', () => {
  const {controller, query, root} = setup(null, false), buttons = [button('light'), button('dark')];
  controller.connect(buttons);
  controller.connect(buttons);
  assert.equal(query.listenerCount, 1);
  controller.destroy();
  assert.equal(query.listenerCount, 0);
  buttons[1].click();
  query.change(true);
  assert.equal(root.dataset.theme, 'light');
});
test('bootstrap tolerates denied localStorage access and missing media support', () => {
  const root = {dataset:{}, style:{}};
  const host = {document:{documentElement:root, readyState:'complete', querySelectorAll:() => []},
    get localStorage() { throw Error('blocked getter'); }, matchMedia() { throw Error('unavailable'); }};
  assert.doesNotThrow(() => bootstrap(host));
  assert.equal(root.dataset.theme, 'light');
});
test('browser bootstrap is loaded before styles and exposes a named theme selector', () => {
  const html = fs.readFileSync(path.join(__dirname, '../studio/static/index.html'), 'utf8');
  const script = html.match(/<script\b[^>]*src="\/static\/studio-theme\.js[^\"]*"[^>]*>/);
  assert.ok(script, 'early theme bootstrap must exist');
  assert.ok(script.index < html.indexOf('rel="stylesheet"'));
  assert.doesNotMatch(script[0], /\b(?:async|defer|type="module")\b/);
  assert.match(html, /aria-label="Tema de la interfaz"/);
  assert.match(html, /data-theme-choice="light"/);
  assert.match(html, /data-theme-choice="dark"/);
});
