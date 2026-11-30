# Referencias para el hito de boceto a color

Imágenes aportadas por el usuario para discutir y preparar la transferencia
determinista de color. Son referencias de entrada y contexto; no son salidas
producidas ni validadas por TrazoStudio. Todos los archivos actuales son PNG
RGB de 1254 × 1254 píxeles y se conservan sin modificación.

## Par inicial

- [boceto.png](boceto.png): boceto magenta que define geometría y tinta protegida.
- [boceto-color.png](boceto-color.png): referencia cromática inicial. Contiene
  contornos negros, sombras, detalles y franjas de fondo que no coinciden
  necesariamente con los límites del boceto. El primer hito propone colores
  planos; no copia su imagen completa ni garantiza correspondencia automática.

## Contexto para otras etapas

- [estilo-gibli.png](estilo-gibli.png): acabado pictórico con texturas y cambios
  de dibujo. Nombre original del archivo aportado.
- [estilo-realista.png](estilo-realista.png): referencia realista con volumen,
  textura y cambios de geometría.
- [boceto fino -estilo gibli.png](<boceto fino -estilo gibli.png>): acabado
  pictórico con contornos más finos y detalles adicionales.
- [estilo-deco.png](estilo-deco.png): archivo adicional aportado durante la
  planificación. En esta entrega sus bytes coinciden con los de
  `boceto fino -estilo gibli.png`; se conservan ambos nombres originales.

Estas variantes amplían el contexto de producto. No amplían el alcance
del primer hito a modelos de IA, catálogo de estilos, texturas o realismo.

## Transferencia de colores planos implementada

El flujo está disponible en **Color → Colorear desde referencia**. El
[manifiesto del motor](evidence-flat-v1/manifest.json) identifica entradas,
regiones, decisiones de prueba y hashes de salida, además de tiempos y memoria
observados. Dos ejecuciones por caso producen los mismos mapas, asignaciones,
RGBA e informes normalizados. La política de prueba confirma propuestas
automáticas y bloquea dudas; no equivale a aprobación artística humana.

Para reproducir el caso inicial desde la raíz del repositorio:

```powershell
python experiments/flat-color-probe.py experiments/boceto-a-color/boceto.png experiments/boceto-a-color/boceto-color.png experiments/boceto-a-color/evidence-flat-v1/initial --engine --repeat 2 --artifacts experiments/evidence-studio-editor/flat-color-engine/initial
```

Para el caso de 4 millones de píxeles, añadir `--synthetic-4m` y usar otra
carpeta de salida. El script de navegador está en
[`tests/browser/flat_color.py`](../../tests/browser/flat_color.py), requiere
Playwright como herramienta de pruebas y un servidor Studio ya iniciado.

El par inicial produce 27 regiones: 13 propuestas y 14 por revisar antes de
los bloqueos de regiones sin píxeles editables. Ambos contadores de integridad
son cero. Los halos y el ruido del boceto original siguen visibles; los casos
con geometría o textura diferentes exigen revisión y no demuestran soporte
de estilos. El [registro de progreso](../../docs/superpowers/plans/2026-11-30-flat-color-transfer-progress.md)
detalla la integración y sus comprobaciones.

## Integridad de los originales

| Archivo | SHA-256 |
|---|---|
| `boceto.png` | `c6389450fc337ee8cffbdac0207d340dabdccaf7fffd1a6d6372f5c2c3b379f8` |
| `boceto-color.png` | `e46db6c699160f6209ff0811468b7604dbce32a5cae170ab8b096d8686e56c8e` |
| `estilo-gibli.png` | `97a417a2f42620d21a3e97dd361b435cb69cf8e60254d13bd9a642d283a91718` |
| `estilo-realista.png` | `83b02e1f29408681cfc3cb285b7b9b5d7d22f7a6c2f671b015aa06882c3c5e55` |
| `boceto fino -estilo gibli.png` | `c47c2ed78fa1bf1c659f4aeb09b890f3b9394ff9c4a79a1965c1133a97955c80` |
| `estilo-deco.png` | `c47c2ed78fa1bf1c659f4aeb09b890f3b9394ff9c4a79a1965c1133a97955c80` |

## Documentos del hito

- [Diseño y límites](../../docs/superpowers/specs/2026-11-30-flat-color-transfer-design.md).
- [Plan de implementación](../../docs/superpowers/plans/2026-11-30-flat-color-transfer.md).

Estado al guardar este conjunto: **planificación; implementación pendiente**.
