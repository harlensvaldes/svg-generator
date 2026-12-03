# Revisión independiente de instalación

Revisor efímero, separado del implementador, contexto limitado al mandato y archivos de instalación. Solo lectura, sin repetir la suite histórica ni generar imágenes.

Verificó los 36 hashes instalados/staging; 68 respaldos exactos; 353 archivos protegidos fuera de la lista afectados intactos; candidato y ZIP originales intactos; perfil igual al CORE; configuración que mantiene nombre y ruta habitual; enlaces operativos sin dependencia de la carpeta candidata; organizador, resolver y configuración general sin cambios. Preflight del rollback PASS.

Hallazgo P2: el instalador inicial usaba escritura directa, cuyo fallo a mitad de archivo impediría restauración automática con guardas estrictas de hash. No ocurrió ese fallo en el proyecto. Se corrigieron tanto instalación como restauración con temporal en el mismo directorio, flush/fsync y reemplazo atómico. La prueba con fallo simulado durante el segundo reemplazo restauró el preestado y retiró incorporaciones/temporales. Evidencia: atomic-failure-rehearsal.json.

Revisión posterior del delta: P2 cerrado, sin nuevos hallazgos dentro del alcance. No se modifica la validación para excusar resultados; estas correcciones afectan únicamente al mecanismo de despliegue/recuperación del expediente. La invocación nativa se verifica en la sesión independiente del coordinador, con recibo separado.
