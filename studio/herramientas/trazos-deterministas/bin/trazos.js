#!/usr/bin/env node
/* Command line for the deterministic stroke tools. Read-only for its inputs:
   it never writes to an input path and refuses to overwrite without --force. */
'use strict';
const fs = require('node:fs');
const path = require('node:path');
const {toolkit, readFile} = require('../src/node.js');

const USAGE = `trazos-deterministas · inspección y validación de solo lectura

  trazos fingerprint <entrada>
  trazos diagnose <entrada> [--config config.json] [--out informe.json]
  trazos compare <entrada> --a ID --b ID [--config config.json] [--out medidas.json]
  trazos inspect <entrada> [--out inventario.json] [--csv inventario.csv]
  trazos render <entrada> --out vista.svg [selección] [presentación]
  trazos validate --d0 <entrada> --df <entrada> [--inversions registro.json]
                  [--expect-d0 HUELLA] [--expect-df HUELLA] [--out resultado.json]
  trazos capture-script [--points] [--out captura.js]
  trazos import-capture <captura.json> [--out resumen.json]

Entradas: proyecto .trazo, edición serializada, captura del Studio activo o
documento de trazos, todos en JSON.

Selección (se combinan con «y»; cada opción admite varios valores separados por comas):
  --ids a,b       identificadores reales o su sufijo numérico
  --zone Z        identificador o nombre exacto de zona      --unzoned  sin zona
  --group G       identificador o nombre exacto de grupo
  --pass P        main, detail o micro

Presentación:
  --rest dim|hide|normal        tratamiento de los trazos no seleccionados
  --frame canvas|focus|x,y,w,h  encuadre en píxeles de la imagen
  --color-by stroke|zone|pass
  --labels none|focus|all       --label-text suffix|id|position
  --per-page N                  --page N|all
  --markers none|focus|all      --route   marca el sentido del recorrido
  --thin                        dibuja el eje de cada trazo con grosor fijo
  --background [opacidad]       imagen original del proyecto, si está disponible
  --width PX                    --title TEXTO

Opciones comunes: --force (permite sobrescribir una salida) · --editor-document <ruta>
Códigos de salida de validate: 0 PASS · 1 FAIL · 2 INDETERMINADO. Errores de uso: 64. Datos no legibles: 65.`;

class UsageError extends Error {}
const FLAGS = new Set(['unzoned', 'route', 'thin', 'force', 'points', 'help']);
const OPTIONAL = new Set(['background']);

function parse(argv) {
  const positional = [], options = {};
  for (let i = 0; i < argv.length; i++) {
    const arg = argv[i];
    if (!arg.startsWith('--')) { positional.push(arg); continue; }
    const name = arg.slice(2);
    if (FLAGS.has(name)) { options[name] = true; continue; }
    const next = argv[i + 1], missing = next === undefined || next.startsWith('--');
    if (OPTIONAL.has(name) && missing) { options[name] = true; continue; }
    if (missing) throw new UsageError(`Falta el valor de --${name}.`);
    options[name] = options[name] === undefined ? next : `${options[name]},${next}`; i++;
  }
  return {positional, options};
}
const list = value => value === undefined ? undefined : String(value).split(',').map(item => item.trim()).filter(Boolean);
const oneOf = (name, value, allowed, fallback) => { if (value === undefined) return fallback; if (!allowed.includes(value)) throw new UsageError(`--${name} admite: ${allowed.join(', ')}.`); return value; };

// An output is refused when it is, or resolves to, a file this run reads:
// the same path, the same path through links, or the same file on disk.
function identity(file) { try { const stat = fs.statSync(file, {bigint: true}); return `${stat.dev}:${stat.ino}`; } catch { return null; } }
function real(file) {
  const absolute = path.resolve(file);
  try { return fs.realpathSync(absolute); }
  catch { try { return path.join(fs.realpathSync(path.dirname(absolute)), path.basename(absolute)); } catch { return absolute; } }
}
function writer(inputs, force) {
  const guarded = inputs.filter(Boolean).map(file => ({real: real(file).toLowerCase(), id: identity(file)}));
  return (file, content) => {
    const target = path.resolve(file), resolved = real(target).toLowerCase(), id = identity(target);
    if (guarded.some(input => input.real === resolved || (id && input.id === id))) throw new UsageError(`«${file}» es una entrada de esta orden; elige otra ruta de salida.`);
    if (fs.existsSync(target) && !force) throw new UsageError(`«${file}» ya existe; usa --force para sobrescribirlo.`);
    fs.writeFileSync(target, content);
    return target;
  };
}
const print = value => process.stdout.write(`${typeof value === 'string' ? value : JSON.stringify(value, null, 2)}\n`);

function load(file) {
  if (!file) throw new UsageError('Falta el archivo de entrada.');
  if (!fs.existsSync(file)) throw new UsageError(`No existe «${file}».`);
  return readFile(file);
}
function requireComplete(snapshot) {
  if (!snapshot.status.complete) { const error = new Error(snapshot.status.problems.map(p => p.message).join(' ')); error.data = true; throw error; }
  return snapshot;
}
function background(snapshot, value) {
  if (!value) return null;
  const source = snapshot.context?.sections.find(section => section.id === 'fuente')?.value;
  if (!source || !/^image\/(png|jpeg|webp|gif)$/.test(source.type) || typeof source.data !== 'string') throw new UsageError('Esta entrada no contiene la imagen original; --background solo funciona con un proyecto .trazo.');
  const opacity = value === true ? 0.3 : Number(value);
  if (!(opacity > 0 && opacity <= 1)) throw new UsageError('--background admite una opacidad entre 0 y 1.');
  return {href: `data:${source.type};base64,${source.data}`, opacity};
}
function summary(inventory) {
  const {strokes, zones, groups, extraction, ...rest} = inventory;
  return {...rest,
    zones: zones.map(({members, ...zone}) => zone), groups: groups.map(({members, ...group}) => group),
    extraction: extraction.sequence ? {...extraction, sequence: `${extraction.sequence.length} identificadores (en la salida completa)`} : extraction,
    strokes: `${strokes.length} trazos (usa --out para el inventario completo)`};
}

function main(argv) {
  const [command, ...rest] = argv;
  if (!command || command === 'help' || command === '--help') { print(USAGE); return 0; }
  const {positional, options} = parse(rest);
  if (options.help) { print(USAGE); return 0; }
  const kit = toolkit({editorDocument: options['editor-document']});
  // EditorDocument and its pinned hash are inputs of every command.
  const writes = files => writer([...files, ...kit.dependencyFiles], options.force);

  if (command === 'capture-script') {
    const script = kit.capture.script({points: Boolean(options.points)});
    if (options.out) writes([])(options.out, `${script}\n`); else print(script);
    return 0;
  }

  if (command === 'fingerprint') {
    const snapshot = load(positional[0]);
    print({tool: kit.tool, source: snapshot.source, fingerprint: snapshot.fingerprint, status: snapshot.status,
      strokes: snapshot.document ? snapshot.document.strokes.length : null});
    return snapshot.status.complete ? 0 : 65;
  }

  if (command === 'import-capture') {
    const snapshot = load(positional[0]), write = writes([positional[0]]);
    const report = {tool: kit.tool, source: snapshot.source, fingerprint: snapshot.fingerprint, status: snapshot.status,
      strokes: snapshot.document ? snapshot.document.strokes.length : null, rendererGeometry: Boolean(snapshot.renderer)};
    if (options.out) write(options.out, `${JSON.stringify(report, null, 2)}\n`);
    print(report);
    return snapshot.status.complete && !snapshot.status.stale ? 0 : 2;
  }

  if (command === 'diagnose' || command === 'compare') {
    const snapshot=requireComplete(load(positional[0])), inventory=kit.inspector.inspect(snapshot);
    const configuration=options.config?JSON.parse(fs.readFileSync(options.config,'utf8')):{};
    const result=command==='diagnose'?kit.diagnostics.run(inventory,configuration):kit.diagnostics.compare(inventory,options.a,options.b,configuration);
    if(options.out)writes([positional[0],options.config])(options.out,JSON.stringify(result,null,2)+'\n');
    print(options.out?{status:result.status||'comparison',stats:result.stats,output:options.out}:result);
    return result.status==='partial'?2:0;
  }

  if (command === 'inspect') {
    const snapshot = requireComplete(load(positional[0])), write = writes([positional[0]]);
    const inventory = kit.inspector.inspect(snapshot);
    if (options.out) write(options.out, `${JSON.stringify(inventory, null, 1)}\n`);
    if (options.csv) write(options.csv, kit.inspector.csv(inventory));
    print(summary(inventory));
    return 0;
  }

  if (command === 'render') {
    if (!options.out) throw new UsageError('render necesita --out <archivo.svg>.');
    const snapshot = requireComplete(load(positional[0])), write = writes([positional[0]]);
    const inventory = kit.inspector.inspect(snapshot);
    const query = {ids: list(options.ids), zones: list(options.zone), groups: list(options.group), passes: list(options.pass), unzoned: options.unzoned};
    const filtered = Object.values(query).some(value => value !== undefined);
    let focus = null;
    try { focus = filtered ? kit.inspector.select(inventory, query) : null; } catch (error) { throw new UsageError(error.message); }
    const frame = options.frame && options.frame.includes(',') ? options.frame.split(',').map(Number) : oneOf('frame', options.frame, ['canvas', 'focus'], 'canvas');
    if (Array.isArray(frame) && (frame.length !== 4 || !frame.every(Number.isFinite) || frame[2] <= 0 || frame[3] <= 0)) throw new UsageError('--frame x,y,w,h necesita cuatro números y un tamaño positivo.');
    const described = [options.zone && `zona ${options.zone}`, options.group && `grupo ${options.group}`, options.pass && `pasada ${options.pass}`, options.unzoned && 'sin zona', options.ids && 'por identificador'].filter(Boolean).join(' · ');
    const base = {
      focus, frame, filter: described || undefined,
      rest: oneOf('rest', options.rest, ['dim', 'hide', 'normal']),
      colorBy: oneOf('color-by', options['color-by'], ['stroke', 'zone', 'pass']),
      labels: oneOf('labels', options.labels, ['none', 'focus', 'all']),
      labelText: oneOf('label-text', options['label-text'], ['suffix', 'id', 'position']),
      markers: oneOf('markers', options.markers, ['none', 'focus', 'all']),
      perPage: options['per-page'] ? Number(options['per-page']) : undefined,
      width: options.width ? Number(options.width) : undefined,
      route: Boolean(options.route), thin: Boolean(options.thin), title: options.title, background: background(snapshot, options.background),
    };
    if ((base.perPage !== undefined && !(Number.isFinite(base.perPage) && base.perPage >= 1)) || (base.width !== undefined && !(Number.isFinite(base.width) && base.width >= 200 && base.width <= 20000))) throw new UsageError('--per-page debe ser al menos 1 y --width estar entre 200 y 20000.');
    const written = [];
    if (options.page === 'all') {
      const first = kit.render.view(inventory, {...base, page: 1}), digits = String(first.meta.labels.pages).length, parsed = path.parse(options.out);
      for (let page = 1; page <= first.meta.labels.pages; page++) {
        const result = page === 1 ? first : kit.render.view(inventory, {...base, page});
        written.push({file: write(path.join(parsed.dir, `${parsed.name}-p${String(page).padStart(digits, '0')}${parsed.ext}`), result.svg), ...result.meta});
      }
    } else {
      const page = options.page ? Number(options.page) : 1;
      if (!Number.isInteger(page) || page < 1) throw new UsageError('--page admite un número de página o «all».');
      const result = kit.render.view(inventory, {...base, page});
      written.push({file: write(options.out, result.svg), ...result.meta});
    }
    print({views: written.map(({file, frame: f, strokes, labels, width, height}) => ({file, width, height, frame: f, strokes,
      labels: {page: labels.page, pages: labels.pages, labelled: labels.labelled.length, overlapped: labels.overlapped.length}}))});
    return 0;
  }

  if (command === 'validate') {
    if (!options.d0 || !options.df) throw new UsageError('validate necesita --d0 y --df.');
    const inputs = [options.d0, options.df, options.inversions].filter(Boolean), write = writes(inputs);
    const d0 = load(options.d0), df = load(options.df);
    let log = null;
    if (options.inversions) {
      if (!fs.existsSync(options.inversions)) throw new UsageError(`No existe «${options.inversions}».`);
      try { log = JSON.parse(fs.readFileSync(options.inversions, 'utf8')); } catch { const error = new Error('El registro de inversiones no es JSON válido.'); error.data = true; throw error; }
    }
    const result = kit.integrity.compare(d0, df, {inversions: log, expected: {d0: options['expect-d0'], df: options['expect-df']}});
    if (options.out) write(options.out, `${JSON.stringify(result, null, 1)}\n`);
    print({verdict: result.verdict, documentVerdict: result.documentVerdict, summary: result.summary,
      rules: result.rules.map(r => ({id: r.id, status: r.status, detail: r.detail, affected: r.affected.length})), observations: result.observations.map(o => o.note)});
    return result.verdict === 'PASS' ? 0 : result.verdict === 'FAIL' ? 1 : 2;
  }
  throw new UsageError(`Orden no reconocida: ${command}.`);
}

try { process.exitCode = main(process.argv.slice(2)); }
catch (error) {
  process.stderr.write(`${error.message}\n${error instanceof UsageError ? '\nUsa «trazos help» para ver las opciones.\n' : ''}`);
  process.exitCode = error instanceof UsageError ? 64 : 65;
}
