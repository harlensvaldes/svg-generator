# Integración del revelado de microtrazos

Estado: integrada en el reproductor oficial del Studio local, disponible en http://127.0.0.1:8765 tras recargar la página. Incluye el addendum de configuración. Revisión independiente técnica PASS; sin commits ni push.

## Uso

En Reproducción del dibujo, **Animación de microtrazos** permite elegir **Dibujar con la mano** o **Revelar sin desplazamiento de la mano**. La selección corresponde al proyecto actual y se guarda en sus opciones. La vista previa, el reproductor y la exportación consumen el mismo renderer y la misma modalidad.

En el panel Configuración, **Animación en proyectos nuevos** establece la preferencia local del navegador para futuras creaciones. Su valor inicial es revelar. No cambia el proyecto abierto. Los históricos sin propiedad explícita siguen en modalidad convencional y conservan la ausencia al guardar. Las opciones explícitas guardadas prevalecen siempre.

Acceso programático del proyecto actual:

```js
await StudioEditor.organization.getPlaybackSettings();
await StudioEditor.organization.setPlaybackSettings({microstrokes: 'reveal'});
await StudioEditor.organization.setPlaybackSettings({microstrokes: 'draw'});
```

Discovery y schemas anuncian ambos métodos. Los payloads inválidos se rechazan. La modificación es de configuración: no genera una transacción geométrica, regeneración de extracción ni cambio en selección/historial.

## Verificación

| Comprobación | Resultado |
| --- | --- |
| Regresión Python completa | 339 PASS |
| Regresión Node completa, raíz y toolkit | 489 pruebas: 488 PASS, 1 SKIP preexistente, 0 FAIL |
| Revisión independiente focalizada | 61/61 PASS; sin bloqueos |
| Guardado/reapertura real de la cabra recuperada | Documento, 166 recorridos, orden, colores, resultado y opciones originales conservados; únicamente cambia la modalidad cuando se selecciona explícitamente |
| Histórico sin edición | Integridad global PASS; propiedad nueva ausente |
| Selección explícita de draw o reveal | Persiste; reapertura y roundtrip PASS |
| Addendum en navegador real | Nuevos según preferencia; históricos draw; explícitos respetados; preferencia persistente sin alterar ni ensuciar el proyecto actual |
| Casos de renderer | Mixto, inicial, final, consecutivos, sin microtrazos y exclusivamente microtrazos |
| SVG/Canvas, avance y retroceso | Mismas muestras de progreso; ningún microtrazo es objetivo de la mano en reveal |
| Raster final de los seis casos | 0 píxeles diferentes entre modalidades |
| Exportación existente | GIF y MP4 descargados mediante el flujo oficial, fixture desechable de 6 segundos |
| Entorno activo | HTML y ocho recursos de producción servidos coinciden exactamente con los archivos actuales |
| Alcance | 562 archivos inventariados; 18 cambios permitidos, 544 intactos; HEAD intacto |

La comparación de integridad entre un proyecto original y su selección explícita conserva el resultado del validador: documento PASS y diferencia autorizada en configuración. No se convierte esa diferencia en una identidad global ficticia. La igualdad raster se verifica sin compresión; no implica igualdad binaria de vídeos.

El experimento A/B aceptado no se repitió. Las exportaciones realizadas son regresión funcional con geometrías simples desechables. No se atribuyen nuevas mejoras perceptivas ni mediciones de reposicionamiento: esas conclusiones siguen siendo las previamente aceptadas por el Owner.

## Decisiones y límites

El tiempo que antes consumían los microtrazos se redistribuye proporcionalmente entre los recorridos dibujados, conservando la duración configurada. Los microtrazos mantienen su posición en la secuencia. Si todos son microtrazos, sus apariciones siguen posiciones acumuladas normalizadas durante la duración de trazado y la mano permanece oculta. No se introduce ningún umbral de clasificación.

Pausa, reinicio, desplazamiento temporal, velocidad y fundido conservan los contratos del timeline. La duración temporal del modal y la duración de exportación siguen siendo controles existentes independientes. GIF conserva su cadencia anterior; MP4 compone ahora el color disponible con fundido final. El renderer Canvas redibuja las rutas visibles por fotograma, O(n), para permitir búsquedas temporales deterministas: no se afirma una mejora de coste computacional.

No se modificaron extractor, detector magenta, EditorDocument, geometría, clasificación, originales, formato, agentes, skills ni experimentos aceptados. Los pins congelados de candidatos permanecen intactos; no se afirma su revalidación ni promoción.

## Evidencia

Carpeta: `artifacts/evidence/TS-ANIMATION-MICROSTROKE-REVEAL-INTEGRATION-001/`.

- `implementation-report.md`, `independent-review.md`, `integration.diff`.
- `baseline-tests.json`, `final-python.log`, `final-node.log`.
- `browser/results.json`, `browser/configuration-policy.json`, comparaciones de integridad y proyectos de prueba guardados.
- `browser/renderer-fixtures.json`, `browser/exports.json`, GIF/MP4 de regresión y capturas finales del control y preferencias.
- `prestate.json`, `scope-integrity.json`, `live-server.json`.

Los intentos iniciales del harness detectaron supuestos incorrectos del propio test: estado pending ya presente, menú Exportar cerrado y lanzamiento anterior al guardado del nuevo HTML. Se corrigieron esas condiciones y las verificaciones finales pasaron; no se reparó ni regeneró el documento de referencia.
