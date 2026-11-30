(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else {
    root.StudioTheme = api;
    api.controller = api.bootstrap(root);
  }
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  'use strict';
  const STORAGE_KEY = 'trazostudio.theme.v1';
  const validTheme = value => value === 'light' || value === 'dark';

  function readPreference(storage) {
    try {
      const value = storage?.getItem(STORAGE_KEY);
      return validTheme(value) ? value : null;
    } catch (_) { return null; }
  }

  function resolveTheme(storage, prefersDark) {
    return readPreference(storage) || (prefersDark ? 'dark' : 'light');
  }

  function createController({documentElement, storage, mediaQuery}) {
    let preference = readPreference(storage);
    let theme = preference || (mediaQuery?.matches ? 'dark' : 'light');
    let buttons = [], detachButtons = [];

    function render() {
      documentElement.dataset.theme = theme;
      documentElement.style.colorScheme = theme;
      for (const button of buttons) {
        const selected = button.dataset.themeChoice === theme;
        button.setAttribute('aria-pressed', String(selected));
        button.tabIndex = selected ? 0 : -1;
      }
    }

    function setTheme(value) {
      if (!validTheme(value)) return false;
      preference = theme = value;
      try { storage?.setItem(STORAGE_KEY, value); }
      catch (_) { /* The explicit choice still lasts for this session. */ }
      render();
      return true;
    }

    function disconnectButtons() {
      for (const detach of detachButtons) detach();
      detachButtons = [];
      buttons = [];
    }

    function connect(controls) {
      disconnectButtons();
      buttons = Array.from(controls).filter(button => validTheme(button.dataset.themeChoice));
      buttons.forEach((button, index) => {
        const click = () => setTheme(button.dataset.themeChoice);
        const keydown = event => {
          let next;
          if (event.key === 'ArrowRight' || event.key === 'ArrowDown') next = (index + 1) % buttons.length;
          else if (event.key === 'ArrowLeft' || event.key === 'ArrowUp') next = (index + buttons.length - 1) % buttons.length;
          else if (event.key === 'Home') next = 0;
          else if (event.key === 'End') next = buttons.length - 1;
          else return;
          event.preventDefault();
          setTheme(buttons[next].dataset.themeChoice);
          buttons[next].focus();
        };
        button.addEventListener('click', click);
        button.addEventListener('keydown', keydown);
        detachButtons.push(() => {
          button.removeEventListener('click', click);
          button.removeEventListener('keydown', keydown);
        });
      });
      render();
    }

    function systemChanged(event) {
      if (preference) return;
      theme = event.matches ? 'dark' : 'light';
      render();
    }
    if (mediaQuery?.addEventListener) mediaQuery.addEventListener('change', systemChanged);
    else mediaQuery?.addListener?.(systemChanged);
    render();
    return {setTheme, connect, getTheme:() => theme, destroy() {
      disconnectButtons();
      if (mediaQuery?.removeEventListener) mediaQuery.removeEventListener('change', systemChanged);
      else mediaQuery?.removeListener?.(systemChanged);
    }};
  }

  function bootstrap(host) {
    if (!host?.document) return null;
    let storage, mediaQuery;
    try { storage = host.localStorage; } catch (_) { /* Storage can be denied before getItem. */ }
    try { mediaQuery = host.matchMedia('(prefers-color-scheme: dark)'); } catch (_) { /* Default to light. */ }
    const controller = createController({documentElement:host.document.documentElement, storage, mediaQuery});
    const connect = () => controller.connect(host.document.querySelectorAll('[data-theme-choice]'));
    if (host.document.readyState === 'loading') host.document.addEventListener('DOMContentLoaded', connect, {once:true});
    else connect();
    return controller;
  }

  return {STORAGE_KEY, resolveTheme, createController, bootstrap};
});
