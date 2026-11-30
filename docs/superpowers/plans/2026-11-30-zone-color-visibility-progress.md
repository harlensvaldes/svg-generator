# Visibilidad del color al revisar zonas

- Decisión: preferencia temporal de inspección, independiente de `state.enabled.color`, el documento y su historial. El ojo global y `setView` forman parte de la vista normal; reutilizarlos cambiaría la configuración de capas guardada.
- Control: **Mostrar capa de color**, junto a **Ver zonas**. Oculta solo las dos representaciones del color (original y simplificada) dentro del visor Trazos, conservando el mapa de zonas. Se recuerda al alternar espacios y vuelve a visible al cargar una imagen o proyecto nuevo.
- Sin color disponible o con el ojo global apagado, aparece desmarcado y deshabilitado, con la causa indicada. Color, original, animación, paleta y exportaciones conservan su comportamiento normal.
- TDD: cuatro pruebas nuevas fallaron primero por la ausencia de la preferencia/control; después pasaron las cuatro. Suite completa Node: **121/121**, sin omisiones. `git diff --check` correcto.
- QA nativa ejecutada por raíz: **19/19**, con PNG, SVG de color editado, invariancia de serialización/exportación/selección, cambio de espacios, ojo global, tema, móvil y nuevo origen. Evidencia: `experiments/evidence-studio-editor/zone-color-visibility/browser-report.json`; capturas revisadas visualmente por el agente de frontend, sin problemas observados.
