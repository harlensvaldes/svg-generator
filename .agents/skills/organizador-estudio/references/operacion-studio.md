# Operación del Studio

Operación verificada del Studio local (interfaz en español, `http://127.0.0.1:8765`). La interfaz es la fuente de verdad para el proyecto `.trazo`; la API y la CLI complementan con evidencia y automatización.

## Flujo de interfaz

1. **Cargar entrada:** `Archivo → Abrir imagen` o `Cambiar imagen` (selector de archivos) o `Abrir proyecto` para `.trazo`.
2. **Tinta:** `Máscara → Selección de tinta`; para bocetos magenta elegir `Tinta magenta (tonos)` (el umbral queda deshabilitado). Revisar la máscara antes de generar.
3. **Generar capas** y esperar el cierre del diálogo «Generando tus capas». El pie del lienzo informa `N trazos · ancho × alto px`.
4. **Trazos → Zonas y grupos:** `Proponer zonas`, seleccionar una zona para marcar sus filas en `Secuencia de dibujo`, `✎` para renombrar, arrastre o `Alt + ↑/↓` para ordenar la lista, `Aplicar por objeto` / `Por objeto` para aplicar.
5. **Pasadas:** seleccionar trazos en la secuencia (clic; `Mayús + clic` añade o quita) y fijar el combo `Pasada`. El aviso «Orden pendiente de actualizar» ofrece `Actualizar orden`.
6. **Color:** `Color → Analizar colores` prepara los grupos; `Margen de protección` admite 0–3 px. La animación y el GIF usan el color editado solo si los grupos fueron analizados.
7. **Exportar:** menú `Exportar` de la cabecera; véase [exportación](exportacion.md).

## Identificadores estables para automatización

- `#editor-seek`: slider *Avance*, rango 0–1000; al fijar el valor hay que disparar los eventos `input` y `change`.
- `#editor-group-name`: campo del diálogo de renombrar zonas/grupos; su confirmación es el botón «Crear grupo» incluso al renombrar.
- `#project-name`: nombre del proyecto (elemento editable, no `<input>`).
- Combos `Zona principal` y `Pasada`: visibles con el panel `Zonas y grupos` abierto y una selección activa.
- Las descargas (exportaciones y `Guardar proyecto`) se materializan en la carpeta de descargas del navegador; verificar ahí el archivo.

## API local

- `POST /api/jobs` + `GET /api/jobs/{id}`: generación con progreso y cancelación; `POST /api/convert`: conversión directa.
- `POST /api/mask-preview`, `POST /api/color-groups`, `POST /api/animation/gif`, `POST /api/export-edited`, `POST /api/export-strokes`, `POST /api/paint-reveal`.
- La API no sustituye a la interfaz para el estado del proyecto: zonas, pasadas y orden viven en la sesión del editor y se conservan en el `.trazo`.

## Evidencia geométrica externa

`.venv\Scripts\python.exe -m svg_generator entrada.png -o trazos.svg --layer strokes --ink-mode magenta` genera el SVG con los mismos índices de trazo cuando la configuración coincide con la del Studio (comprobar que el número de paths coincide). Analizar los atributos `d` para cajas y centroides por trazo.
