# Publicaci?n del trabajo pendiente ? 4 de diciembre de 2026

El Owner autoriz? commit y push de todo el trabajo y dejar limpio el ?rbol. Se publican los cuatro commits locales anteriores, la reconciliaci?n de dependencias, la candidata de organizaci?n jer?rquica y la producci?n de cinco oficios con sus originales, proyecto, v?deo y evidencia. Se conservan las reservas hist?ricas y actuales; esta publicaci?n no constituye aceptaci?n art?stica ni promoci?n estable.

La producci?n mantiene su dictamen PARCIAL: integridad y reapertura verificadas, reservas gr?ficas localizadas y percepci?n temporal continua INDETERMINADA. No se repiti? la producci?n ni se modific? el c?digo del producto para publicar.

Verificaci?n de publicaci?n:

- JavaScript: 306/306 PASS en 37 archivos.
- Python: 352/356 PASS, cuatro FAIL en `test_runtime_reconciliation.py`. Estas comprobaciones fijan organizador 1.1.0-rc.2, instrucciones con cambios exclusivamente de versi?n y preservaci?n anterior a la evoluci?n jer?rquica. El checkout contiene organizador 1.2.0-rc.3 y skill 2.1.0-rc.1. Se conserva el verificador hist?rico sin cambiar sus expectativas, relajar sus reglas ni convertir FAIL en PASS. Los cierres previos describen ese alcance hist?rico.
- Candidata jer?rquica actual: 9/9 PASS. La dependencia jsonschema 4.26.0 que faltaba se instal? en .venv; la segunda regresi?n completa ya no tiene errores de importaci?n.
- `git diff --check`: comprobado antes de stage; se comprobar? tambi?n el ?ndice.
- SVG/ZIP/MP4 e integridad de la producci?n: se reutilizan las verificaciones del mismo candidato, cuyos hashes est?n en `output/productions/cinco-oficios-20261204/files-validation.json`.
- Sin nombres de credenciales, claves privadas ni patrones habituales de tokens detectados en los archivos nuevos de texto; ning?n archivo nuevo supera 45 MiB.

Se ampl?a `.gitattributes` con -text para el skill organizador y la evidencia del encargo, de modo que Git conserve los bytes fijados por manifiestos y las descargas originales. No se reconstruyen ni sustituyen ZIP hist?ricos. La evidencia de descarga fallida de cero bytes permanece identificada como fallo; el proyecto v?lido es el de nombre expl?cito `original-trabajo-descarga-valida.trazo`.

Los directorios ignorados de artefactos, backups, logs privados, cach?s y .venv permanecen locales conforme a la pol?tica existente. ?rbol limpio significa ausencia de cambios rastreados o archivos no ignorados pendientes; no significa borrar esos datos locales.

Log completo de la regresi?n Python y resumen estructurado en esta misma carpeta. El push ser? normal, sin force, a origin/main; se verificar? la igualdad del SHA remoto y local y el estado vac?o al terminar. No se realizaron correcciones de producto ni cambios en los verificadores durante esta publicaci?n.
