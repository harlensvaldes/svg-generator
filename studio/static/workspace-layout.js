(function (root, factory) {
  const api = factory();
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.WorkspaceLayout = api;
})(typeof globalThis !== 'undefined' ? globalThis : this, function () {
  const STORAGE_KEY = 'trazostudio.sidebars.v1';
  function loadSidebars(storage, narrow) {
    const defaults = {leftCollapsed:false, rightCollapsed:Boolean(narrow)};
    try {
      const value = JSON.parse(storage?.getItem(STORAGE_KEY) || 'null');
      return value && typeof value.leftCollapsed === 'boolean' && typeof value.rightCollapsed === 'boolean'
        ? {leftCollapsed:value.leftCollapsed, rightCollapsed:value.rightCollapsed} : defaults;
    } catch (_) { return defaults; }
  }
  function saveSidebars(storage, state) {
    try { storage?.setItem(STORAGE_KEY, JSON.stringify({leftCollapsed:state.leftCollapsed, rightCollapsed:state.rightCollapsed})); }
    catch (_) { /* Browser storage may be disabled. */ }
  }
  return {STORAGE_KEY, loadSidebars, saveSidebars};
});
