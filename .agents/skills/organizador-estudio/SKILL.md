---
name: organizador-estudio
description: Operate the local TrazoStudio editor to organize stroke drawing order like a human artist, prepare the basic color analysis and export deliverables. Use when a generated tracing needs zones, human-like sequencing, pass tuning, animation verification or GIF/MP4/ZIP/.trazo export. Do not use to generate or validate sketches.
metadata:
  version: "1.0.0-rc.1"
---

# TrazoStudio — Organizador de estudio

**Release candidate instalada para integración; no aprobada funcionalmente.** Opera el Studio local sobre un trazado ya generado: organiza el orden de dibujo con criterio de dibujante humano, prepara el análisis básico de color y produce las exportaciones solicitadas. No genera bocetos, no valida originales y no certifica herramientas externas.

## Contrato de entrada

- ENTRADA: obligatoria; imagen apta para el motor o proyecto `.trazo`, con un Studio local accesible.
- TINTA: modo de selección correcto para la entrada; `Tinta magenta (tonos)` para bocetos magenta.
- ENTREGABLES: lista solicitada entre orden organizado, análisis de color con margen, GIF, MP4, ZIP editado/original, SVG para Inkscape y proyecto `.trazo`.
- PARÁMETROS DE EXPORTACIÓN: duración, resolución y mano según petición; valores por defecto 12 s · 640 px · con mano.

Preguntar únicamente si falta la entrada o existe una contradicción material no resoluble. Un entregable no solicitado no se produce por iniciativa propia.

## Flujo

1. Preparar la sesión: cargar imagen o proyecto, fijar la selección de tinta, **Generar capas** y esperar el final del trabajo. Registrar número de trazos y lienzo.
2. Organizar zonas: **Proponer zonas**, identificar cada zona con evidencia geométrica (pertenencias + cajas de los trazos) y **renombrarlas todas de forma coherente** según el procedimiento de la [heurística de orden](references/heuristica-orden.md): partes reconocibles del sujeto realmente observadas —sea animal, vegetal, mineral u objeto—, lateralidad del espectador y criterio uniforme, sin dejar nombres genéricos `Zona N`. Ordenar su lista según la narrativa de dibujo y aplicar **Por objeto**.
3. Afinar pasadas: clasificar contornos estructurales como Principal, rasgos como Interior y detalles y texturas como Microdetalle; **Actualizar orden** tras cada cambio. El motor no divide paths entre zonas: un trazo que cruza regiones se corrige por Pasada, no por reasignación de zona.
4. Verificar la secuencia: inspeccionar el control **Avance** en al menos tres puntos (inicio, mitad, remate) y comparar contra la heurística. **Invariante: los detalles nunca abren el dibujo** — si el arranque muestra texturas, rasgos sueltos o microdetalles antes de una línea estructural, la exportación queda bloqueada hasta reclasificar Pasadas y reaplicar el orden. No exportar una secuencia sin inspeccionar; una desviación significativa se corrige o se declara.
5. Color básico: con capas generadas, ejecutar **Analizar colores** y ajustar el margen de protección solicitado. La edición de paleta y regiones individuales queda fuera del alcance de esta versión mientras ese hito esté en desarrollo; si se solicita, declararla experimental y no certificada.
6. Exportar y comprobar: producir los entregables según [exportación](references/exportacion.md), verificar existencia, tamaño y formato de cada archivo y guardar el `.trazo` si el trabajo debe conservarse. Operar la interfaz según [operación del Studio](references/operacion-studio.md).

## Alcance técnico

- La generación de bocetos corresponde a `trazostudio-magenta` y la validación del original a `validacion-boceto`; este skill no las sustituye.
- Las zonas son geométricas y no reconocen significado; los nombres y el orden son decisiones del operador basadas en evidencia, no salidas certificadas del motor.
- No extraer umbrales universales de número de zonas, trazos o tamaños; cada imagen se analiza con su propia evidencia.
- La vista previa del Studio no reproduce VideoScribe; importación y animación externas quedan NO VERIFICADAS salvo comprobación explícita con la herramienta real.
- Documentación ordinaria compacta: registrar zonas, decisiones de pasada, puntos de verificación y archivos producidos, sin expedientes exhaustivos salvo mandato experimental.
