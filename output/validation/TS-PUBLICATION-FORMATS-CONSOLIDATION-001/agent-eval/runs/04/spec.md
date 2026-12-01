# Especificación de formato — dragón amistoso (MP4 Full HD)
- Preset: generic-video-fullhd (internal, sin plataforma). 16:9 horizontal.
- Boceto de trabajo: pedir 16:9 al generador (objetivo 1920x1080). Capacidades nativas del generador: desconocidas; medir lo obtenido. Si no es 16:9 exacto, ampliar con blanco (canvas_adapter.py) en un derivado; nunca recortar/escalar/deformar el original. Máx. subida 12 MB.
- Márgenes experimentales (no vinculantes) sobre 1920x1080: 96 px laterales, 54 px sup/inf; separación 33 px.
- Proteger: rostro/expresión (región esencial); envolvente completa hocico–punta de cola, alas, patas, cuernos (cuerpo entero, sin cortes intencionales).
- Export target: 1920x1080 MP4 (trazo_preset). Alcanzable hoy: 640x360, fps 30 solicitado no garantizado, duración 6/12/20 s (por defecto 12), sin audio, solo trazos sobre blanco. Entorno: partial.
- Contrato completo: contract.json
