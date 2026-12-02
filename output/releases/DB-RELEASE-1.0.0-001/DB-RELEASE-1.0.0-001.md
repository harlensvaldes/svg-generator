# DB-RELEASE-1.0.0-001 · cierre local para auditoría

**Versiones estables preparadas, verificadas e instaladas. Pendiente auditoría final del arquitecto antes de consolidar en Git.** Fecha: 2026-12-02. HEAD se conserva en `b6336ee921a8ec32fee76b9e4f00c9c6bd9f782e`; sin commit, tag ni push. Cero llamadas generativas y ninguna campaña nueva.

## Decisión y alcance

El [mandato íntegro del Owner y del arquitecto](OWNER-DECISION.md) acepta la calidad artística y utilidad técnica de los resultados examinados en FINAL-EVIDENCE-REVIEW-001 y autoriza la promoción a primera versión estable. Esta decisión no convierte resultados históricos indeterminados en aprobados, no garantiza futuras generaciones, no certifica coloreado/animación y mantiene la validación individual de cada encargo.

| Componente | Versión instalada | Paquete distribuible |
|---|---|---|
| formatos-boceto | 0.3.0 | [formatos-boceto-0.3.0.zip](packages/formatos-boceto-0.3.0.zip) |
| trazostudio-magenta | 1.0.0 | [trazostudio-magenta-1.0.0.zip](packages/trazostudio-magenta-1.0.0.zip) |
| validacion-boceto | 0.1.2 | [validacion-boceto-0.1.2.zip](packages/validacion-boceto-0.1.2.zip) |
| dibujante-bocetos | 1.0.0 | [dibujante-bocetos-1.0.0.zip](packages/dibujante-bocetos-1.0.0.zip) |

Cada ZIP contiene identidad, README, instalación, dependencias, capacidades, límites, inventario y manifiesto SHA-256. El paquete del agente incluye las tres dependencias idénticas a los paquetes individuales. [Hashes externos de los cuatro ZIP](packages/SHA256SUMS.txt) · [Inventario y hashes de modificaciones](modifications.json).

## Qué cambió

Se actualizaron versiones, dependencias, estados de promoción y documentación de distribución. Resolver/adaptador pasan a 0.3.0; se adaptan únicamente constantes/docstring y expectativas de versión/hash de las pruebas. Su AST operativo permanece idéntico. Los prompts común, básico y avanzado permanecen byte a byte; catálogos, datos, fuentes y contrato de salida 2.0 no se alteran. La revisión de datos 2026.12.01-rc.2 no es la versión semántica del componente y se conserva como identificador histórico.

Se documenta PyMuPDF/MuPDF 1.26.6, disponible en este entorno, con el procedimiento usado para los cinco renders de FINAL-EVIDENCE-REVIEW-001. Es una opción de renderizado, no dependencia obligatoria. Se mantienen otros renderizadores aprobados y la obligación de declarar NO VERIFICADA cualquier comprobación sin vía válida. No se modifica el motor, exportador, organizador ni capacidad artística.

Se modifican 12 archivos preexistentes y se añaden 14 archivos de documentación/manifiestos a los componentes. [Diff completo candidata → estable](candidate-to-stable.diff). Copias originales de los archivos sustituidos en candidate-backup; snapshot previo de hashes en prestate.json. Las convenciones previas de saltos de línea se conservan para facilitar revisión.

## Verificación

- Estructura: tres skills válidos en staging, ZIP extraído e instalación final.
- Aplicación: **293 tests Python pasan** en .venv; **158 tests JavaScript pasan**. Los archivos de aplicación probados no cambiaron después.
- Formatos: **60 pruebas, 58 pasan y 2 se omiten**, tanto en instalación como en copias portables. Omisiones: archivo de investigación no incluido y búsqueda de ancla del repositorio en una prueba existente; no se convierten en PASS. Se comprobaron aparte los cuatro blob IDs registrados del exportador y todos coinciden, sin alterar código.
- El primer intento con Python global falló por ausencia de numpy; se conservó como fallo del entorno y se repitió la suite con el entorno del proyecto, sin instalar dependencias ni modificar requirements.
- Integridad: cuatro ZIP y todos sus inventarios/manifiestos verificados; tres skills instalables por separado; instalación local de 54 archivos idéntica a la carga distribuida. [Verificación de paquetes](package-verification.json) · [Instalación](installation-verification.json).
- Conservación: 9701 archivos previos fuera del alcance de modificación mantienen sus hashes, incluyendo baselines, evidencia histórica, revisión visual anterior, motor, exportador, organizador y prompts normativos. HEAD e índice sin cambios. No se borraron evidencias.
- [Sesión nativa nueva](NATIVE-RECOGNITION.md): recibió explícitamente dibujante-bocetos 1.0.0 y las tres dependencias estables, coincidentes con disco. Es evidencia nueva de recepción del perfil en este runtime, con el límite de testimonio de sesión y sin telemetría independiente del selector. No constituye una nueva prueba artística.

Comprobaci?n de whitespace: `git diff --check` sin opciones se?ala los CR de archivos CRLF conservados como whitespace por su atributo `-text`; con `git -c core.whitespace=cr-at-eol diff --check` pasa. No se cambia configuraci?n ni se normalizan originales.

Los resultados son comprobaciones de release e integridad, no una reclasificación de campañas ni certificación universal. [Resumen verificable](verification-summary.json).

## Uso, instalación y límites

[Guía profesional](GUIDE.md) · [Instalación individual y agente completo](INSTALLATION.md). Distinguen portabilidad documental, compatibilidad probada acotada e integración nativa. No afirman compatibilidad universal entre proveedores.

Se conservan variabilidad artística, posibles incumplimientos del generador, dificultades en ojos/pestañas/detalles densos, irregularidades de extracción, disponibilidad condicionada de visión/renderizadores, validación por encargo, exclusión de coloreado/animación y zonas seguras internas pendientes de evaluación empírica. El presupuesto de corrección y los contratos operativos no se amplían.

**Punto de parada:** documentación, cuatro distribuibles e instalación local listos para revisión. Esperar auditoría final del arquitecto antes de commit, tag o push.
