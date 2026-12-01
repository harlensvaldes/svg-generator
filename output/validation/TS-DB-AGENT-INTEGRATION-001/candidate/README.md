# dibujante-bocetos · 1.0.0-rc.1

Paquete candidato de integración documental. **Sin aprobación funcional; sin pruebas integradas ejecutadas.** No genera imágenes ni instala software por abrirlo.

La definición y contrato operativo íntegros están en [.codex/agents/dibujante-bocetos.toml](.codex/agents/dibujante-bocetos.toml). Su única clave ejecutable de configuración es `developer_instructions`; la versión figura en comentario, en el texto y en [DEPENDENCIES.json](DEPENDENCIES.json), sin inventar campos del esquema del anfitrión. [.codex/config.toml](.codex/config.toml) conserva el registro relativo existente.

## Dependencias

| Dependencia | Clasificación | Alcance |
|---|---|---|
| [formatos-boceto](.agents/skills/formatos-boceto/SKILL.md) 0.1.0 | Documental obligatoria, incluida; experimental | Geometría, formato, encuadre y márgenes; no aprueba arte ni variantes |
| [trazostudio-magenta](.agents/skills/trazostudio-magenta/SKILL.md) 1.0.0-rc.1 | Documental obligatoria, incluida; RC | Contrato gráfico estricto, planificación y generación autorizada |
| [validacion-boceto](.agents/skills/validacion-boceto/SKILL.md) 0.1.1 | Documental obligatoria, incluida | Inspección, conformidad, calidad, origen de defectos y recomendación |
| Herramienta generativa compatible | Capacidad del entorno necesaria para crear imágenes | `imagegen` si está disponible; otra implementación compatible y autorizada puede cumplir la función. No se incluye generador, SDK, clave ni proveedor fijo |
| Visión, píxeles, hashes y recortes | Capacidades del entorno necesarias según comprobación | No se certifica una comprobación ausente. El paquete no implementa adaptadores de imagen |
| Motor existente, evidencia compatible y render SVG | Opcionales para el boceto; necesarios para afirmar la comprobación técnica correspondiente | Diagnóstico estático, sin desarrollo del motor ni entrega SVG de producto por defecto |
| Referencias positivas | Opcionales; no incluidas ni cargadas automáticamente | Solo suministradas o autorizadas; no se adoptan MARK de C1 ni diagnósticos humanos como referencias |

La identidad gráfica, los invariantes y las pruebas obligatorias del encargo no se dispensan por falta de herramienta. La capacidad sin prueba se declara NO VERIFICADA y se delimita la entrega posible. La guía `imagegen` del entorno tiene reglas propias de uso, que deben leerse si se utiliza: este paquete no las sustituye ni autoriza un fallback CLI/API silencioso. Su versión semántica no se expone aquí y no se inventa.

## Reutilización

Conservar la estructura `.codex/` y `.agents/` bajo una raíz común. Resolver las rutas de skills desde esa raíz y `config_file` desde `.codex/`. No depende de una ruta de equipo ni de los archivos del checkout original. Las referencias complementarias a expedientes en los README pueden faltar fuera del repositorio; no son dependencias operativas. Las referencias internas necesarias están incluidas.

Para incorporarlo a otro proyecto, conservar trabajo previo y fusionar el registro del rol con su configuración existente; no sobrescribir un `.codex/config.toml` ajeno completo. No se incluye instalador automático ni infraestructura nueva de agentes. Otro anfitrión puede reutilizar el texto y skills mediante su mecanismo de roles existente; la compatibilidad nativa de ese anfitrión debe comprobarse, no se presume.

El registro TOML y los hashes acreditan configuración/contenido, no selección nativa, inferencia ni lectura efectiva de skills. Debe probarse la invocación real de `dibujante-bocetos` en un contexto nuevo antes de afirmar integración funcional. No se presume que un proceso ya iniciado haya recargado esta versión.

La comparación de [SHA256SUMS](SHA256SUMS) verifica archivos, no calidad artística. El uso del agente no exige ejecutar los auxiliares de verificación del expediente. No contiene rutas absolutas, dependencias del modelo director ni assets de las investigaciones.

## Uso ordinario

Interpretar y planificar; generar solo con autorización; mirar conjunto y regiones relevantes; comparar etapas si se ejecuta comprobación técnica; decidir y entregar el boceto con observaciones compactas. Mantener el original y revalidar cambios. Máximo dos intentos adicionales dentro del presupuesto autorizado, sin multiplicarlo por variantes. No corregir por una preferencia no vinculante sin daño demostrado ni eludir bloqueos del proveedor.

La especialidad termina en el boceto. No colorear, animar, certificar VideoScribe, modificar contratos/motor/baselines ni cambiar el estado RC por autodeclaración. Un expediente experimental ampliado requiere mandato explícito.
