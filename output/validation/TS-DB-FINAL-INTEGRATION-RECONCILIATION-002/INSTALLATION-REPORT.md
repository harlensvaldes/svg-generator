# Instalación RC2 — RECONCILIATION-002

El Owner autorizó expresamente la instalación. Se instalaron **dibujante-bocetos 1.0.0-rc.2**, **trazostudio-magenta 1.0.0-rc.2** y **validacion-boceto 0.1.2-rc.1**; **formatos-boceto 0.3.0-rc.1** se conservó íntegro.

Antes de escribir se contrastaron los 161 archivos del inventario, se verificó la ausencia de archivos nuevos en sus ámbitos protegidos, el SHA-256 del paquete `17bc6c8e151ca609f1e428e3c931f2c1d10f2f959c23530d8f935ea071ece335`, su manifiesto y el formato instalado. Se volvieron a comprobar los ámbitos antes de cada reemplazo. Se sustituyeron siete archivos; otros siete de los componentes autorizados ya coincidían. Los archivos anteriores se conservaron en [installation-backup](installation-backup/); el [registro](installation-log.json) identifica los cambios.

Después de instalar, los 39 archivos del manifiesto y los 161 archivos del inventario contrastado coincidieron con los hashes esperados. El TOML es válido, declara las tres versiones y el registro `.codex/config.toml` apunta al perfil instalado. Los tres skills pasan su validador estructural. Las pruebas del skill de formatos registran **60 pruebas, 58 aprobadas y dos omitidas**, con las limitaciones de las omisiones documentadas en la adopción. [Resultados](post-install-verification.json) · [pruebas](post-install-tests.txt).

**Reconocimiento nativo: NO VERIFICADO.** Se comprobó el registro y la lectura del TOML, pero la interfaz de colaboración disponible en esta sesión no expone el parámetro `agent_type` necesario para seleccionar el rol nativo y comprobar que el runtime recibe esta nueva versión. El preflight histórico acreditó RC1, no RC2. No se sustituye esa comprobación por un agente genérico ni se declara reconocimiento del runtime por inferencia.

Sin generación de imágenes, cambios del organizador, motor, exportador o baselines, ni commits. RC2 no se promueve y no tiene aprobación funcional. No se inició la campaña final; queda pendiente la autorización del Owner.
