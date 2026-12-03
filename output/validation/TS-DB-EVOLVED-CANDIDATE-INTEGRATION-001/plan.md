# Integración operativa 1.1.0-rc.1

Mandato adjunto TS-DB-EVOLVED-CANDIDATE-INTEGRATION-001. Ejecución autorizada; no promoción.

1. Inventariar instalación real Hito 3, dependencias, referencias compartidas y modificaciones locales; respaldo recuperable y hashes antes de editar.
2. Ensayar rollback sobre copia; rechazar cambios locales posteriores, restaurar solo archivos de la lista afectada, conservar archivos ajenos.
3. Instalar perfil bajo nombre existente, compositor y catálogo Doodle. Reubicar núcleo/lock en agents/dibujante-bocetos, contratos en docs/dibujante-bocetos; integrar checker y las 17 pruebas sin cambiar comportamiento. No alterar resolver, configuración de agentes ni organizador.
4. Verificar los 17 tests, dependencias, referencias, hashes y conservación de otros agentes. Ejecutar nueva sesión nativa en raíz principal, sin override ni carpeta candidata, cero imágenes.
5. Si falla condición obligatoria, restaurar mediante rollback. Si pasa, entregar versión candidata predeterminada, informe y procedimiento de recuperación. No commits/push.

Decisión de rutas: conservar resolución desde raíz TrazoStudio; ninguna ruta ejecutable depende de output/candidates. El paquete original permanece inmutable. La procedencia histórica en el lock no es una ruta de ejecución.
