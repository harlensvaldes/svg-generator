# Dibujante candidato 1.1.0-rc.1

Este directorio es un entorno candidato autocontenido. No se instala sobre `.codex` ni `.agents` del proyecto estable. Conserva el nombre del especialista: `dibujante-bocetos`. No hay un agente compositor ni otro especialista con función duplicada.

## Invocación

**Codex con carpeta de proyecto:** abre esta carpeta candidata como proyecto y crea una conversación nueva. Escribe:

> Usa dibujante-bocetos de este entorno candidato. Confirma que recibiste 1.1.0-rc.1 / DB-EVOLVED-RC1 antes de trabajar. Dibuja un pulpo Doodle humorístico básico.

El registro en disco no recarga una conversación ya abierta. Si responde con 1.0.0, no continúes con esa sesión: abre una nueva en la carpeta candidata o usa el lanzador explícito. No copies el perfil candidato sobre el estable para resolverlo.

**Codex CLI / terminal PowerShell:** desde esta carpeta:

```powershell
.\Start-Candidate.ps1 -Encargo 'Un pulpo Doodle humorístico básico'
.\Start-Candidate.ps1 -Encargo 'Un zorro Doodle avanzado a color plano, horizontal 16:9'
.\Start-Candidate.ps1 -Encargo 'Una astronauta Anime avanzada con cel-shading'
.\Start-Candidate.ps1 -SoloDocumental -Encargo 'Un chico Doodle serio, frontal y con brazos a los lados'
```

El lanzador usa el `codex` disponible en PATH; admite `-CodexPath 'ruta/codex.exe'` si hace falta. Abre Codex interactivo con cwd candidato y una sobreescritura **solo del proceso** del perfil `agents.dibujante-bocetos.config_file`. No cambia permisos, confianza, credenciales, modelo ni proveedor. Mantén las políticas de ejecución normales de PowerShell; no uses bypass para este paquete.

El prompt es la autorización del encargo, no de una campaña ilimitada. `-SoloDocumental` prohíbe generar. Para generar, la sesión necesita una herramienta de imágenes disponible y autorizada; tener CLI o Python no garantiza esa herramienta. Si falta, el dibujante debe decirlo y conservar el trabajo preparado, sin recurrir silenciosamente a otra API. La prueba nativa de implementación y su inventario de herramientas se entregan en el informe externo; no se ha generado ninguna imagen con este candidato durante esa prueba.

## Dependencias y diferencias

`dependencies.lock.json` enumera procedencia, versión y hash de cada archivo. Python 3.10+ para los resolvers/guardas (verificación de TOML de pruebas requiere 3.11+); Pillow solo para adaptaciones/inspección de imágenes cuando se usen, no para composición documental. Las herramientas de generación, visión y extracción pertenecen al entorno, no al ZIP.

Se reutilizan formatos-boceto 0.3.0, trazostudio-magenta 1.0.0, validacion-boceto 0.1.2, estilos-ilustracion y estilos-coloreado 0.1.0 y composicion-prompt-imagen 0.1.0-rc.1. Solo el catálogo de ilustración tiene una copia candidata versionada para apuntar a Doodle V2.1; el resolver de estilos se conserva byte por byte. Los contenidos históricos incluidos como dependencias no son instrucciones para activar experimentos antiguos.

Frente al estable: el candidato compone cláusulas específicas en vez de concatenar bloques completos, desarrolla autónomamente dirección Doodle, consolida tres modos y conserva un registro de obligaciones. Color genérico original puede resolverse a color-plano sin preguntar una decisión ordinaria. Estilo, complejidad, acabado y formato son independientes. MARK permanece apagado salvo autorización de un encargo experimental y lista de rasgos; no lo activa la palabra Doodle.

Color original no significa recolorear un dibujo existente. Las solicitudes de preservación de una imagen necesitan su flujo propio; transformación fotográfica no incorporada. La conformidad generativa, separación cromática, extracción y animación no se deducen de la integración documental y requieren evidencia posterior.

## Volver al estable y distribución

Termina la sesión candidata. Abre una conversación nueva en el proyecto habitual y usa su `dibujante-bocetos`, sin el lanzador ni override candidato. Ningún archivo estable se sustituyó, por lo que no hay que restaurarlo. La configuración actual del checkout puede incluir ampliaciones experimentales previas (Hito 3); volver a ella no equivale a reinstalar retrospectivamente una distribución histórica pura 1.0.0. Para una distribución 1.0.0 pura usa su paquete histórico aprobado sin sobrescribir trabajo local.

Para trasladar el candidato, extrae el ZIP en una carpeta separada y abre esa carpeta. Verifica SHA256SUMS.json y `python -B scripts/candidate_integration.py dependencies`. No requiere modificar CODEX_HOME ni registrar un nombre nuevo. No copiar archivos individuales sobre skills instalados. Las restricciones del entorno receptor y la disponibilidad de herramientas siguen aplicando.
