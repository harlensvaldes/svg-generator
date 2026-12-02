# TS-OT-STUDIO-INTEGRATION-001

Objetivo: integrar la capacidad determinista existente en Trazos y permitir limpiar exclusivamente entidades vacías de forma explícita y reversible. Mandato: adjunto del Owner, 2 de diciembre de 2026. Ejecución autorizada; no promoción estable, commits ni push.

Arquitectura: documento activo → captura coherente/cache → inspector y render compartidos de trazos-deterministas → controles de la secuencia y anotaciones del lienzo existente. EditorDocument.pruneEmpty → change/commit existentes → una entrada de historial. JavaScript UMD sin dependencias; servidor FastAPI únicamente sirve los recursos estáticos existentes.

Alternativas: un segundo visor incrustado duplicaría la experiencia; una implementación geométrica en el frontend duplicaría algoritmos. Se integran controles compactos en la secuencia, con información en las propiedades actuales. El encuadre es un viewBox visual temporal del mismo SVG: conserva el zoom/pan del editor y se restaura con Vista completa. Las capas de referencia se ocultan durante esa inspección para no desalinearlas. IDs paginados, selección independiente de filtros. No se toca el motor ni el exportador.

Restricciones globales: preservar todos los cambios previos, originales y expedientes históricos. No editar skills, agentes ni otros backlog. rc.3 es candidata, no estable. Mantener el pin de EditorDocument y las invariantes del validador.

Revisión prioritaria: filtros y controles no disparan dirty global; no-op sin historial; referencias inválidas rechazan antes de limpiar; cache se invalida por contenido incluso ante mutación en el mismo objeto; cambios de proyecto reinician filtros y encuadre; guardado/reapertura conserva todos los recorridos y solapamientos.

- [x] Registrar Git, hashes y respaldo de componentes; ejecutar baseline.
- [x] Implementar y probar pruneEmpty puro, actualizar lock/versión/documentación rc.3. Archivos: editor-document.js, tests/editor_prune_empty.test.cjs y metadatos de trazos-deterministas. Contrato: validar antes, devolver copia, conservar campos y orden, no mutar entrada.
- [x] Adaptador de inspección en stroke-inspector.js; reutilizar project.read, inspector.inspect/select y render.view. Probar cache, recaptura y solo lectura. Anotaciones identificadas en el render compartido, sin otro algoritmo.
- [x] Integrar en studio-editor.js, stroke-workspace.js, index.html/CSS y mount estático en app.py. Reutilizar selección, lista, propiedades, historial. Pruebas UI contra instancia aislada y copias reales.
- [x] Verificar cabra y maniquí: búsqueda, filtros, selección bidireccional, encuadre, aislamiento, IDs, edición/undo/redo, no dirty por inspección. Capturas de estados comprobados.
- [x] Limpieza real, fixtures adversos, guardar y reabrir copia. D0/Df del módulo, conservación exacta y undo/redo.
- [x] Revisión independiente del cambio, pruebas finales pertinentes, paquete rc.3 y ZIP verificables. Inventario de modificaciones y experiencia/fricciones. Copia actualizada del backlog con cambios únicamente de estado acreditado; original histórico intacto.

Autorrevisión: los quince apartados del mandato se asignan a estos pasos. No se requiere una decisión adicional del Owner para las elecciones reversibles de implementación descritas.
