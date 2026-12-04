# Contrato de integración · candidata 0.1.0-rc.2

Agente `organizador-trazos 1.1.0-rc.2`. Flujo: inspección → organización materializada → acabado selectivo opcional/autorizado → validación final → guardado y reapertura de copia independiente. Acabado no activa permiso en una misión de inspección/validación sola. La organización natural sigue teniendo prioridad.

## Responsabilidades que no cambian

- `inspeccion-trazos 0.1.0`: lectura visual/estructural e IDs. Se reutilizan sus observaciones vigentes, no se repite la interpretación global.
- `organizador-estudio 2.0.0`: zona/grupo/pasada/orden/dirección autorizados; su prohibición de eliminación/fusión sigue aplicando a esa fase.
- `optimizacion-geometrica 0.1.0-rc.2`: única excepción del perfil para eliminar/fusionar microtrazos, después de la organización, con autorización, vecinos acotados, máximo candidato 30 s/5 simulaciones.
- `validacion-secuencia 0.1.0`: conserva su schema, reglas, dictámenes literal/documental, evaluación artística y reapertura real. No se convierte en validador de nuevas geometrías por cambio de etiqueta.

## Traspaso mínimo y evidencias

**Entrada:** referencia a D0 de organización y Dsemántico de inicio de acabado, estrategia materializada, huella y orden vigentes, IDs/contexto/articulaciones relevantes adquiridos antes, autorización de eliminación/fusión y límites. No se exige otra taxonomía o reconstrucción semántica. Si cambia documento o contexto, reconciliar solo lo afectado; sin evidencia suficiente, conservar.

**Salida:** Doptimizado real y su huella; decisiones de conservar/eliminar/fusionar con ID micro objetivo y vecinos; registro temporal y recuento por método (consultas, simulaciones con intentos incluidos, aplicaciones, commits y replays); propuestas/snapshots/recibos de las operaciones; orientaciones, mapping y recta añadida cuando proceda; condiciones de detención y límites. Puede ser una nota compacta más recibos, sin otro sistema de memoria o nuevo formato de proyecto.

## Tres comprobaciones separadas

1. **D0→Dsemántico:** reutiliza la evidencia de organización si continúa vinculada a las mismas huellas/dependencias. No atribuyas a acabado una organización nueva.
2. **Dsemántico→Doptimizado:** ejecuta/retén el resultado real del comparador general. Sin geometría modificada puede dar PASS literal; con una eliminación/fusión legítima puede dar FAIL de cardinalidad/IDs/geometría: **conservar ese FAIL y sus reglas**, sin cambiarlo a PASS ni rebajar el validador. Añade integridad específica real de cada operación y cadena de snapshots: no afectados y orden relativo exactos, segmentos orientados preservados en exacta, único L declarado en proximidad, referencias/contexto/color comprobados. Distingue «operación autorizada con prueba específica» de «conservación literal». No otorgues autoridad a un hash o un recibo por sí solo.
3. **Doptimizado→guardado/reabierto:** `validacion-secuencia` compara el estado resultante con la descarga y reapertura reales. Conserva contexto protegido completo (flatColor, colorEditor, assets, opciones, versiones, fuente, máscara), y la permutación/decisiones que realmente queden. Un PASS de este tramo no borra el resultado literal del tramo anterior ni prueba arte.

Evalúa además prioridad semántica, apariencia antes/después y reproducción con configuración idéntica donde exista evidencia válida. No convertir cobertura binaria/raster de una región en conformidad artística global. Una dimensión sin evidencia suficiente queda INDETERMINADA; los fallos se mantienen identificados por alcance. No emitas un único PASS que oculte cambios autorizados, FAIL o pendientes.

El guardado independiente utiliza TrazoStudio, no edición JSON. La corrección aceptada TS-PROJECT-PERSISTENCE-INTEGRITY-001 separa defaults de ejecución y datos persistidos; no autoriza borrar opciones/registros existentes o normalizar evidencia. Conservar históricos y detenerse ante nuevos cambios protegidos injustificados.
