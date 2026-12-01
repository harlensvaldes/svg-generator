# validacion-boceto · v0.1.1

Skill documental independiente para inspeccionar bocetos de TrazoStudio. Entrada: [SKILL.md](SKILL.md). Implementado para revisión; **sin aprobación funcional del skill**. No registra ni modifica `dibujante-bocetos` y no incluye algoritmos, ejecutables, assets o generadores.

v0.1.1 incorpora únicamente la aclaración G04 sobre obligatoriedad/daño funcional y las modalidades de documentación experimental y ordinaria. La evidencia favorable con reservas de VALIDACION-BOCETO-TEST-001 corresponde a v0.1.0; no se presenta como nueva prueba de comportamiento de v0.1.1. El contrato de calidad de referencia conserva su identificador v0.1.0 y sus criterios.

## Uso y portabilidad

Invocar con la petición original, imagen fuente, variante y contrato gráfico aplicable; añadir máscara/SVG/configuración si existen. Conservar esta carpeta completa: las cuatro referencias internas contienen el procedimiento operativo. No requiere una marca de IA, endpoint, modelo o API concretos.

| Capacidad | Dependencia y alcance |
|---|---|
| Juicio visual de fidelidad/técnica | Visor o herramienta de visión; sin ella, inspección visual NO VERIFICADA |
| Formato/color/opacidad/hash | Lectura real de archivos/píxeles y herramienta de hash; no se deducen del prompt |
| Recortes y ampliaciones | Herramienta determinista, por ejemplo Pillow; puede sustituirse por otra equivalente documentada |
| Extracción estática | Motor TrazoStudio existente y su configuración, o herramienta compatible identificada; sin motor, solo se juzga el original y evidencia disponible |
| Render SVG | Visor/renderizador identificado, por ejemplo navegador o CairoSVG, con escala registrada; parsear XML no equivale a renderizar |
| Regiones y protección | Mapas existentes o segmentador compatible; no incluye flujo de pintura ni garantiza edición |

Fuera de TrazoStudio se conserva la evaluación visual y documental con las herramientas disponibles. El contrato gráfico debe suministrarse: esta carpeta no reproduce íntegramente los contratos de generación. Sin él, su conformidad es INDETERMINADA; pueden completarse otras comprobaciones. Evidencia ausente o incompatible deja NO VERIFICADA la comprobación afectada.

## Fuentes del proyecto (complementarias, no dependencias de portabilidad)

- [Diseño de calidad aceptado con precisiones de alcance](../../../output/validation/TS-DB-QUALITY-CONTRACT-001/QUALITY-CONTRACT-DESIGN-001.md).
- [Contrato gráfico vigente](../trazostudio-magenta/SKILL.md), su [validación](../trazostudio-magenta/references/validation.md), [básica](../trazostudio-magenta/references/basic-variant.md) y [avanzada](../trazostudio-magenta/references/advanced-variant.md).
- [Formato y composición](../formatos-boceto/references/formatos-y-composicion.md).
- [Revisión funcional existente](../../../output/validation/TS-DB-FUNCTIONAL-QUALITY-REVIEW-001/FUNCTIONAL-QUALITY-REVIEW-001.md) y [piloto C0/C1](../../../output/validation/TS-DB-MAGENTA-FACTORIAL-PILOT-001/MAGENTA-FACTORIAL-PILOT-001.md).

Las rutas anteriores se resuelven desde esta carpeta en el checkout; al transportar solo el skill pueden faltar. Su falta no se suple inventando reglas. C0/C1 son referencias experimentales; INCONCLUSO y dictámenes históricos permanecen intactos. Se conserva en v0.1.1 el alcance de v0.1.0 establecido por TS-DB-VALIDATION-SKILL-IMPLEMENTATION-001: boceto y extracción estática; C/A solo aportan riesgos arquitectónicos. Su implementación no autoriza nuevas generaciones ni adopción funcional. La consolidación TS-DB-SKILLS-CONSOLIDATION-001 distingue documentación ordinaria compacta y experimental exhaustiva sin reducir las comprobaciones necesarias.
