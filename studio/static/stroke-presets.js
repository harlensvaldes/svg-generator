/* Starting points specified for Studio; these do not change engine defaults. */
(function (root) {
  'use strict';
  const base = Object.freeze({
    threshold:'90', 'auto-threshold':false, 'ink-mode':'neutral', 'magenta-sensitivity':'50', 'neutral-sensitivity':'50', 'magenta-detector':'classic', 'magenta-amplitude':'15', 'magenta-minimum':'20', 'magenta-luminance-enabled':false, 'magenta-luminance':'128', preprocessing:'none',
    'suppress-dark-texture':false, 'stroke-width':'', 'outer-width':'', simplify:'3',
    'min-path-length':'0', 'stroke-order':'proximity', pupils:'trace'
  });
  const presets = Object.freeze({
    cartoon: {help:'Ideal para ilustraciones con contorno grueso y colores planos.', values:{}},
    texture: {help:'Punto de partida para dibujos con lápiz, plumas o tramas; revisa los detalles.',
      values:{'auto-threshold':true, 'suppress-dark-texture':true}},
    fine: {help:'Conserva más detalle en radios, rejillas y otras líneas finas.',
      values:{'auto-threshold':true, 'ink-mode':'all', simplify:'0.65'}}
  });
  function presetValues(name) {
    if (!Object.hasOwn(presets, name)) throw new Error('Ajuste preestablecido no válido.');
    return {...base, ...presets[name].values};
  }
  function strokeRequestValues(values) {
    const result = {};
    if (!values['auto-threshold']) result.threshold = values.threshold;
    if (values['stroke-width']) result.width = values['stroke-width'];
    if (values['outer-width']) result.outer_width = values['outer-width'];
    return {...result, simplify:values.simplify, pupils:values.pupils, ink_mode:values['ink-mode'], magenta_sensitivity:values['magenta-sensitivity'] ?? '50', neutral_sensitivity:values['neutral-sensitivity'] ?? '50',
      ...(values['magenta-detector'] === 'v2' ? {magenta_detector:'v2', magenta_amplitude:values['magenta-amplitude'], magenta_minimum:values['magenta-minimum'], ...(values['magenta-luminance-enabled'] ? {magenta_luminance:values['magenta-luminance']} : {})} : {}),
      preprocessing:values.preprocessing, min_path_length:values['min-path-length'],
      stroke_order:values['stroke-order'], suppress_dark_texture:values['suppress-dark-texture']};
  }
  function normalizePresetUi(ui) {
    const strokePreset = ui.strokePreset === undefined ? 'custom' : ui.strokePreset;
    const advancedOpen = ui.advancedOpen === undefined ? false : ui.advancedOpen;
    if (!(strokePreset === 'custom' || Object.hasOwn(presets, strokePreset)) || typeof advancedOpen !== 'boolean')
      throw new Error('Los ajustes de vista del proyecto no son válidos.');
    return {strokePreset, advancedOpen};
  }
  const api = {presets, presetValues, strokeRequestValues, normalizePresetUi};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.StrokePresets = api;
})(globalThis);
