# Plan de mejora de la experiencia de TrazoStudio

Estado: cuatro iteraciones implementadas. Los hallazgos y límites de la revisión están en la [auditoría inicial](auditoria-ui-ux.md).

## Objetivo y límites

Facilitar que una persona nueva pueda cargar una imagen, generar sus capas, revisar el resultado, ajustar colores y exportar lo que espera. Mantener la identidad oscura y violeta, la compatibilidad de proyectos y el funcionamiento del motor. Evitar un rediseño puramente cosmético.

En la prueba del usuario con VideoScribe la alineación fue casi perfecta y el ajuste de tamaño, mínimo. Tratar la compatibilidad como un flujo prometedor que se debe documentar y comprobar con más imágenes, sin prometer alineación exacta en todos los casos.

Antes de editar, revisar el estado de Git y conservar los cambios existentes en `studio/static/index.html` y `studio/static/favicon.svg` y cualquier otro trabajo del usuario. Las modificaciones simultáneas de los mismos archivos se coordinarán de forma secuencial.

## Equipo y herramientas

Los agentes son colaboradores de cada sesión, no servicios persistentes: se volverán a crear al ejecutar el plan y recibirán estas tareas y las evidencias disponibles.

| Rol | Responsabilidad | Herramientas previstas |
| --- | --- | --- |
| Coordinación | Mantener el alcance, integrar propuestas y revisar resultados. | Código, documentación y este plan. |
| Auditoría UX y accesibilidad | Observar tareas, identificar fricciones y comprobar teclado, foco, mensajes y tamaños de pantalla. | Navegador y capturas; skill local de Playwright. |
| Diseño frontend | Proponer jerarquía, textos y cambios coherentes con el producto; implementar los cambios acordados. | Skill `frontend-design` de Anthropic y componentes existentes. |
| Pruebas de interfaz | Comprobar los flujos reales, descargas y regresiones; aportar evidencia reproducible. | Skill `webapp-testing` de Anthropic o Playwright local, según el entorno. |
| Revisión funcional | Verificar que proyectos, capas, exportaciones y compatibilidad siguen funcionando. | Suite existente y pruebas sobre resultados reales. |

Las skills externas son guías, no agentes autónomos. Las dos instaladas proceden de [frontend-design](https://github.com/anthropics/skills/tree/main/skills/frontend-design) y [webapp-testing](https://github.com/anthropics/skills/tree/main/skills/webapp-testing), con sus respectivos archivos de licencia. Se revisarán sus instrucciones y compatibilidad con Codex antes de usarlas. Su instalación no instala Playwright ni el navegador. Reutilizar la skill local de Playwright y la skill existente `videoscribe-svg` cuando correspondan.

## Fase 1. Línea base y auditoría

1. Comprobar dependencias, estado del repositorio y puesta en marcha local. Registrar qué pruebas ya pasan y cuáles se omiten; no modificar configuraciones del usuario para que pasen.
2. Recorrer en navegador: carga, generación, máscara, resultado, análisis de colores, edición de paleta y margen, animación, guardado y exportación. Registrar capturas, pasos y problemas observados sin datos sensibles.
3. Revisar estados inicial, procesando, cancelado, error y resultado; foco, navegación por teclado, movimiento reducido y zoom del navegador. Evaluar escritorio como objetivo principal y también tamaños estrechos, sin asumir que todos los flujos móviles funcionan.
4. Documentar hallazgos con evidencia, frecuencia o impacto estimado, pasos de reproducción y distinción entre problemas observados e hipótesis. No inventar resultados de pruebas de usuarios.

**Entregable:** informe priorizado con capturas y línea base de pruebas. **Terminado cuando:** otra persona puede reproducir cada problema prioritario.

## Fase 2. Propuesta de experiencia

1. Definir el recorrido principal y un mapa de acciones: preparar, revisar, ajustar, guardar y exportar.
2. Preparar una propuesta concreta con capturas anotadas o esquemas para los problemas prioritarios. Usar nombres y textos en español, conservar la identidad existente y evitar ocultar funciones necesarias.
3. Precisar qué datos usa cada vista y descarga. Actualmente el ZIP de capas originales conserva esa finalidad; estudiar una acción separada para exportar el resultado editado, manteniendo la descarga de originales.
4. Definir criterios de aceptación por cambio, incluyendo comportamiento, accesibilidad y regresiones. Resolver las decisiones de producto con la evidencia y las instrucciones del usuario.

**Entregable:** propuesta priorizada y criterios verificables. **Terminado cuando:** cada cambio tiene una finalidad y se sabe cómo comprobarlo.

## Fase 3. Implementación por incrementos

Aplicar los cambios en incrementos pequeños, empezando por los problemas de mayor impacto confirmados en la auditoría. Orden inicial orientativo:

1. Claridad del flujo y de los estados: acciones principales, avisos de procesamiento y errores recuperables.
2. Claridad de la edición de color: análisis bajo demanda, identificación de grupos y una forma visible de apreciar el margen de protección sin alterar su cálculo.
3. Claridad de la exportación: diferenciar archivos originales y resultado editado; concretar qué paleta y margen se incluyen en cada formato antes de implementar cualquier cambio funcional.
4. Refinamiento de distribución, accesibilidad y navegación responsive, preservando atajos y controles existentes.

Cada incremento debe incluir solo los cambios necesarios, sus pruebas apropiadas y comprobación visual. No cambiar el algoritmo de trazos ni la geometría de capas como parte de un ajuste cosmético. Mantener los proyectos `.trazo` antiguos y los valores existentes salvo decisión explícita.

## Fase 4. Verificación integral

- Ejecutar `python -m unittest discover -s tests -v` con el entorno del proyecto; comprobar Node y comunicar fallos y pruebas omitidas.
- Cubrir en navegador los flujos críticos con una fixture como `tests/fixtures/unicorn.png`: generar, analizar solo al pulsar, editar paleta y margen, descargar PNG/SVG, guardar y abrir proyecto, y descargar originales. Comprobar los archivos, no solo los mensajes de la interfaz.
- Verificar presets sin regeneración automática, cancelación, máscara, controles de capas, zoom, barras, teclado, foco y tamaños de pantalla seleccionados. Revisar errores de consola.
- Comprobar qué versión de color usa cada vista y exportación de animación; no afirmar que GIF y MP4 incluyen las mismas capas si no es así.
- Inspeccionar dimensiones y alineación de las capas exportadas; conservar lienzo completo y orden de trazos existentes. No prometer equivalencia de visualización en VideoScribe sin repetir la prueba allí.
- Comparar capturas del antes y el después y registrar limitaciones pendientes. Usar pruebas visuales y pruebas de interacción para preguntas distintas.

**Terminado cuando:** la suite aplicable pasa, los flujos críticos se comprueban en navegador y los resultados y limitaciones se documentan. Si alguna verificación depende de VideoScribe o de un entorno no disponible, indicarlo explícitamente.

## Fase 5. Documentación y entrega

Actualizar el README y la guía del Studio solo donde haya cambiado el funcionamiento; documentar el flujo probado en VideoScribe y el posible ajuste manual. Entregar relación de cambios, pruebas ejecutadas, omisiones y siguientes pasos. No hacer commit ni push salvo que se solicite.

## Registro de avance

| Etapa | Estado | Evidencia |
| --- | --- | --- |
| Preparación y selección de skills | Hecha | Skills `frontend-design` y `webapp-testing` instaladas; análisis de código y línea base de 166 pruebas. |
| Auditoría en navegador | Primera revisión hecha | [Hallazgos y capturas](auditoria-ui-ux.md); quedan pendientes lectores de pantalla y revisión más amplia en pantallas estrechas. |
| Propuesta priorizada | Aplicada en la primera iteración | Panel de color, claridad del margen, exportación y navegación por teclado. |
| Implementación y verificación | Primera iteración hecha | ZIP editado y pruebas del recorrido real; la suite completa terminó con 171 pruebas correctas. |
| Documentación y entrega | Primera iteración hecha | README, guía de Studio y guía de VideoScribe actualizados. La comprobación en VideoScribe del nuevo ZIP queda pendiente. |
| Segunda iteración: animación y tamaños intermedios | Hecha | La animación y el GIF usan el color editado; comprobación real de los fotogramas en Edge. Entre 601 y 800 px las barras comparten espacio con el lienzo; prueba de geometría y teclado en tres anchuras. La suite completa terminó con 171 pruebas correctas. |
| Tercera iteración: editores y barras en espacios estrechos | Hecha | Máscara y Grupos de color reservan espacio lateral o inferior según el ancho disponible. En Edge se comprobó la geometría a 390, 601, 700 y 800 px y el acceso a Ajustar con las barras contraídas. También se recorrieron generación, edición de color, descargas ZIP y guardado y apertura de proyecto. La suite terminó con 192 pruebas Python y 37 de JavaScript. |

| Cuarta iteración: pintado editado, barras y accesibilidad | Hecha | El ZIP de pintado respeta la paleta editada; se comprobó el contenido exportado en Edge y la reproducción de una muestra en VideoScribe para Windows. Las barras expandidas se sitúan debajo del lienzo en pantallas de hasta 600 px. Se mejoró el foco durante el análisis de colores y los anuncios de progreso. Pruebas de interfaz en anchuras de 320 a 800 px; 193 pruebas Python y 42 JavaScript correctas. |

Quedan pendientes una revisión con lectores de pantalla reales y pruebas de VideoScribe con más ilustraciones y versiones. La alineación observada en una muestra no garantiza el mismo resultado para todas las imágenes; puede requerirse ajuste manual.
