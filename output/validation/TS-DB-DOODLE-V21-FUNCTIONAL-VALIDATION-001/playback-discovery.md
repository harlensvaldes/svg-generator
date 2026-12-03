# Reproducción existente: descubrimiento de APIs

Inspección de código, sin ejecutar reproducción, sin modificar producto ni originales. Graph `trazostudio-main` consultado primero; no contenía símbolos de los módulos JavaScript del reproductor, por lo que se leyeron los archivos identificados. Esta nota no acredita resultados funcionales de los seis casos.

## Ruta mínima sin sesión del usuario

Un banco aislado puede cargar los archivos existentes `studio/static/animation-timeline.js`, `animation-renderer.js` y opcionalmente `animation-player.js`. Sirve la aplicación en un puerto libre mediante `.venv/Scripts/python.exe -m uvicorn studio.app:app --host 127.0.0.1 --port 8765`; una página de evidencia independiente puede incorporar esos scripts con URL absoluta. No ejecutar los tests completos de Studio, que también editan colores y orden.

La interfaz pública del modal es:

```js
const player = AnimationPlayer.attach({
  available: () => true,
  source: () => svgText,
  duration: () => 20000,
  color: () => null,
  hand: () => ({enabled:true,size:100}),
  onError: message => { throw new Error(message); }
});
await player.show({progress: null, autoplay: true});
await player.show({progress: exactFraction, autoplay: false});
player.close();
```

El modal requiere CSS de Studio: estilos `.editor-animation-player` en `studio-editor.css` y `.drawing-hand` en `extras.css`, además de variables de tema. Su mano usa `/static/drawing-hand.png`; mantener misma procedencia o URL correcta en la página aislada. El CSS de mano es `position:absolute; transform:translate(-9.06%,-4.66%)`, con altura calculada por el renderer. No interpretar su caja de imagen como la punta.

Controles existentes: `.player-play`, `.player-restart`, `.player-duration` (segundos), `.player-seek` (0..1000), botones `[data-player-speed]`, `.player-show-hand`, `.player-hand-size`. El slider puede omitir intervalos muy breves. Para muestras precisas usar `show({progress,autoplay:false})` o las APIs de componentes siguientes.

## Cronología y observación exactas

El modal encapsula la cronología. Este banco usa directamente **los mismos componentes existentes**, sin sustituir sus algoritmos:

```js
// drawing: SVGElement; color: HTMLImageElement; hand: HTMLImageElement;
// stage: contenedor con tamaño explícito y position:relative.
// Aplicar al SVG/color position:absolute,inset:0,width/height:100%;
// al hand la clase drawing-hand del CSS existente; cargar su PNG existente.
const renderer = AnimationRenderer.create({drawing,color,hand,stage});
renderer.load(svgText);
const records = [];
const timeline = AnimationTimeline.create({onUpdate: state => {
  renderer.render(state,{enabled:true,size:100});
  records.push({
    ...state, observedAt:performance.now(),
    hand:{hidden:hand.hidden,left:hand.style.left,top:hand.style.top,
          height:hand.style.height},
    paths:[...drawing.querySelectorAll('path')].map((p,index)=>({
      index,visibility:p.style.visibility,dashoffset:p.style.strokeDashoffset
    }))
  });
}});
timeline.configure({drawingDuration:20000,rate:1,colorDuration:0,hasColor:false});
timeline.restart(true); // reproducción real mediante requestAnimationFrame
timeline.pause();
timeline.seek(exactMilliseconds); // muestra determinista del renderer existente
timeline.play();
timeline.dispose();
```

Conservar por separado registros de reproducción natural y capturas por seek. `AnimationTimeline.create` admite además `now`, `requestFrame`, `cancelFrame`, pero no hace falta reemplazar el reloj para observar reproducción real. Su frecuencia natural es RAF, **no una tasa fija garantizada**. `state()` devuelve elapsed, drawingDuration, colorDuration, totalDuration, rate, running, progress, drawingProgress, colorProgress, phase. Duración efectiva de dibujo = drawingDuration/rate.

Puede grabarse la página aislada con Playwright o capturarse el stage tras cada seek; los tests existentes `tests/browser/studio_flow.py` y `edited_gif.py` ilustran navegador headless y capturas. No ejecutar sus operaciones de edición. Un vídeo de navegador registra salida real del componente, no certifica toda la sesión Studio ni extracción/coloración/exportación completa.

## IDs, geometría e inventario

`AnimationRenderer.load` recorre `parsed.querySelectorAll('path')` en orden, copia únicamente d/fill/stroke/stroke-width/stroke-linecap/stroke-linejoin y no copia IDs. No reordena. Es válido conservar un manifiesto lateral índice -> `Stroke.identifier` -> path original -> path clonado, verificando antes número/orden y atributos copiados. Si el SVG fuente carece de IDs, vincular cada índice al listado exacto de strokes del resultado de `convert_image`, verificando la emisión del renderer SVG. No modificar SVG ni añadir IDs para inspeccionar.

Herramienta offline existente:

```js
const kit = require('./studio/herramientas/trazos-deterministas/src/node.js').toolkit();
const parsed = kit.project.svgPaths(svgText); // root, paths (atributos), supported, reason
if (!parsed.supported) throw new Error(parsed.reason);
const inventory = parsed.paths.map((p,index) => ({
  index,id:p.id ?? null,d:p.d,width:Number(p['stroke-width']),
  geometry:kit.geometry.describe(p.d)
}));
```

`kit.geometry.describe` usa el parser de EditorDocument y devuelve geometría, longitud y bounds; `kit.geometry.walker` también existe. La exportación `geometry.js` ofrece `expand(bounds,margin)`. Su longitud numérica offline y `SVGPathElement.getTotalLength()` del navegador pueden diferir ligeramente: para localizar el instante exacto del reproductor usar la longitud **del navegador**, porque es la usada por éste.

No hay un importador público directo SVG -> documento de inspección identificado. `studio-editor.js:recordFromSvg` es privado y se usa en `generated(data)` junto al resultado completo. `kit.integrity.embeddedStrokes` está explícitamente destinado a comparar, **nunca a construir un documento**. No usarlo para fabricar una captura live ni afirmar una importación Studio real. El inventario directo de SVG debe declararse como tal.

En una sesión real existente, fachada oficial: `await StudioEditor.organization.ready`; `getCapabilities()`, `getDocument()`, `inspect()`, `query(criteria)`. Las consultas documentadas incluyen IDs, closed, longitudes y tamaños de bounds, además de zonas/grupos/pases. No hay consulta XY ROI documentada. Inventario + bounds de geometría existente permite asociar ROI sin reimplementar cálculo de curvas. `inspect` completo requiere snapshot/documento real. CLI existente `capture-script`, `inspect`, `render --frame focus --route --label-text id` sirve cuando se dispone de ese documento real.

## Comportamiento que debe comprobarse en las seis imágenes

`animation-renderer.js` usa `span=Math.max(path.getTotalLength(),.001)`, reparto temporal proporcional a span, dashoffset progresivo y `getPointAtLength()` para la mano. No modela STROKE/MARK/REGION ni pausa especial de punto. Un MARK extraído como varios paths recibe varios recorridos. Un path de longitud cero sigue teniendo span mínimo: puede aparecer visualmente según la geometría/cap del SVG.

Para cada path, intervalo de tiempo = suma previa de spans / suma total * duración efectiva, hasta el acumulado siguiente. Usar antes/mitad/después en capturas por seek, especialmente si el intervalo dura menos que un frame. Esto documenta salida a tiempo exacto; no equivale a visibilidad perceptible a velocidad normal.

La mano solo existe cuando `0 < fraction < 1` para algún path. No hay transición interpolada entre paths ni tiempo de pen lift: cambia inmediatamente al siguiente recorrido; en una frontera exacta puede ocultarse. No llamar a un salto instantáneo un recorrido dibujado entre contornos. Para calificar movimientos innecesarios, relacionar paths redundantes reales y observación temporal, separando problema de extracción y política del player.

El exportador GIF existente no es la mejor evidencia única: `animation-export.js:gifFrame` empieza el dibujo con `(index+5)/(drawingFrames+4)` y GIF usa 10 fps; omite parte inicial y puede no mostrar recorridos mínimos. MP4 usa canvas.captureStream(30), también con límite temporal. El endpoint `/api/animation/gif` codifica frames, no resuelve geometría de reproducción por sí mismo.

La desaparición de una región anatómica ya ausente del raster no puede atribuirse al player; éste solo reproduce paths recibidos. Ninguna de estas APIs demuestra por sí sola coloreado ni compatibilidad de MARK como primitiva semántica.
