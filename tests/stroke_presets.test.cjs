const assert = require('node:assert/strict');
const {test} = require('node:test');
const {presetValues, strokeRequestValues, normalizePresetUi} = require('../studio/static/stroke-presets.js');

test('each preset supplies the requested starting values and resets other trace settings', () => {
  const expected = {
    cartoon: {threshold:'90', 'auto-threshold':false, 'ink-mode':'neutral', simplify:'3', 'suppress-dark-texture':false},
    texture: {threshold:'90', 'auto-threshold':true, 'ink-mode':'neutral', simplify:'3', 'suppress-dark-texture':true},
    fine: {threshold:'90', 'auto-threshold':true, 'ink-mode':'all', simplify:'0.65', 'suppress-dark-texture':false},
  };
  for (const [name, fields] of Object.entries(expected)) {
    const values = presetValues(name);
    for (const [key, value] of Object.entries(fields)) assert.equal(values[key], value, `${name}: ${key}`);
    assert.equal(values.preprocessing, 'none');
    assert.equal(values['stroke-width'], '');
    assert.equal(values['outer-width'], '');
    assert.equal(values['min-path-length'], '0');
    assert.equal(values['stroke-order'], 'proximity');
    assert.equal(values.pupils, 'trace');
  }
  assert.throws(() => presetValues('custom'));
});

test('request options reflect the controls at generation time', () => {
  const values = {...presetValues('cartoon'), threshold:'73', 'stroke-width':'2', 'outer-width':'5',
    'min-path-length':'7', 'stroke-order':'standing', pupils:'circles'};
  assert.deepEqual(strokeRequestValues(values), {threshold:'73', width:'2', outer_width:'5',
    simplify:'3', pupils:'circles', ink_mode:'neutral', magenta_sensitivity:'50', neutral_sensitivity:'50', preprocessing:'none',
    min_path_length:'7', stroke_order:'standing', suppress_dark_texture:false});
  const automatic = strokeRequestValues({...values, 'auto-threshold':true});
  assert.equal('threshold' in automatic, false);
  assert.equal(automatic.width, '2');
  assert.equal(strokeRequestValues({...values, 'ink-mode':'magenta'}).ink_mode, 'magenta');
  assert.equal(strokeRequestValues({...values, 'stroke-order':'width'}).stroke_order, 'width');
});

test('project UI defaults old projects to custom and preserves new state', () => {
  assert.deepEqual(normalizePresetUi({}), {strokePreset:'custom', advancedOpen:false});
  assert.deepEqual(normalizePresetUi({strokePreset:'fine', advancedOpen:true}), {strokePreset:'fine', advancedOpen:true});
  assert.throws(() => normalizePresetUi({strokePreset:'unknown', advancedOpen:true}));
  assert.throws(() => normalizePresetUi({strokePreset:'cartoon', advancedOpen:'true'}));
});
