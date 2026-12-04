Archivos principales: [v?deo completo](video-completo.mp4), [ilustraci?n 16:9](ilustracion-16x9.png), [proyecto editable](organizado.trazo), [trazos SVG](trazos.svg) y [capas editadas](capas-editadas.zip). [Revisi?n independiente](revision-independiente.md).

Entrega PARCIAL para evaluaci?n visual del Owner. Una generaci?n art?stica y una extracci?n. Cero intervenciones humanas. Sin modificaciones del producto, agentes o skills; sin commits ni push. Los cambios preexistentes del checkout se conservaron.

| Dimensi?n | Resultado y alcance |
|---|---|
| Calidad art?stica y encargo | APTO CON OBSERVACIONES: cinco personajes diferenciados, actuaciones teatrales absurdas, oficios legibles debajo y cel-shading. |
| Formato de imagen | 1680 ? 945, 16:9 exacto. Original generado 1672 ? 941 conservado; adaptador oficial a?adi? blanco sin cambiar p?xeles existentes. |
| Conformidad gr?fica estricta | NO CONFORME localizada: rellenos magenta en m?scara teatral y reservas sobre pupilas/sombras. La extracci?n es reconocible; algunos contornos quedan m?s irregulares y se suaviza el detalle crom?tico. |
| Integridad D0 ? Df | PASS del verificador oficial, 19/19 reglas, contexto incluido: 2743 IDs y geometr?as conservados. |
| Guardado y reapertura | PASS acotado: Abrir proyecto real en otra pesta?a; restauraci?n completa, huella id?ntica y archivo vuelto a guardar byte a byte id?ntico. Comparador oficial 19/19 PASS. |
| Archivos exportados | SVG parseable de 2743 paths; ZIP CRC v?lido; MP4 existente y decodificado completamente sin error con base temporal original. |
| V?deo real | H.264, 640 ? 360, 20,040467 s, 577 fotogramas; media real 28,791744 FPS variable. El nominal 60/1 del contenedor no expresa su cadencia efectiva. Exportador solicitado a 30 FPS. |
| Reproducci?n funcional completa | Chrome lleg? a ended=true sin error de v?deo. Hubo 7 fotogramas descartados por el reproductor durante esta prueba; no equivalen a p?rdida demostrada en el archivo. |
| Progresi?n sem?ntica y naturalidad completas | INDETERMINADAS: hubo inspecci?n local de etapas, pero esta sesi?n no dispone de percepci?n multimodal continua del v?deo. Reproducir/decodificar completo y mirar fotogramas no sustituyen esa evaluaci?n. No se emite PASS global. |

Especialistas: dibujante-bocetos 1.1.0-rc.2 candidato; organizador-trazos 1.2.0-rc.3 candidato; revisor independiente de solo lectura. Skills: trazostudio-magenta 1.0.0, estilos-ilustracion y estilos-coloreado 0.1.0, formatos-boceto 0.3.0, composicion-prompt-imagen 0.1.0-rc.1, validacion-boceto 0.1.2, inspeccion-trazos 0.1.0, organizador-estudio 2.1.0-rc.1 y validacion-secuencia 0.1.0. Dependencias vivas: studio-organization 0.1.0-rc.2, trazos-deterministas 0.1.0-rc.4, contrato 1 y pin comprobado.

Tiempo observado: **al menos 14 min 17 s**, desde 15:46:51 UTC hasta 16:01:07 UTC del 4 de diciembre de 2026. La coordinaci?n inicial ocurri? antes del primer reloj y no tiene duraci?n exacta; el total es un l?mite inferior, no una medici?n integral inventada. Incluye esperas. Las ventanas se solapan.

| Etapa | Tiempo registrado |
|---|---|
| Preparaci?n art?stica, generaci?n, inspecci?n y adaptaci?n | Ventana observada dentro de 15:46:51?15:50:20 UTC; inicio exacto de preparaci?n no instrumentado. |
| Llamada art?stica, incluida espera | 38,536 s; 1 llamada, sin segunda generaci?n. |
| Preparaci?n/extracci?n y recuperaci?n D0 | 15:50:20?15:53:22 UTC aproximadamente; motor 3,724745 s. Incluye dos esperas UI de 30 s y recuperaci?n del transporte de descarga. |
| Organizaci?n, guardado y revisi?n local | 446,8 s incluyendo espera por D0 y fricci?n UI; preparaci?n previa del especialista parcialmente solapada. |
| Reapertura y exportaci?n | 28,718 s; reapertura/guardado 6,984 s, MP4 20,390 s, SVG 0,062 s, ZIP 0,235 s. |
| Validaci?n de v?deo y reproducci?n completa | 21,328 s; comprobaci?n adicional de base temporal inferior a un segundo. |
| Revisi?n independiente | Ventana 15:50:30?15:59:15 UTC, 525 s incluidas esperas. |
| Empaquetado de evidencia e informe | Incluido en total; no instrumentado por separado. |

Decisiones aut?nomas: reparto de cinco siluetas radicalmente distintas; personajes completos de izquierda a derecha con su r?tulo; 34 zonas de estructuras/textos y 5 grupos; pol?tica Por objeto. 44 selecciones con lazo oficial, 1 inventario, 1 simulaci?n, 1 transacci?n y 40 operaciones. Ninguna inversi?n, eliminaci?n, fusi?n o campa?a de optimizaci?n. Se conserv? reveal para microtrazos, pero todos los paths estaban clasificados detail: no se atribuye beneficio de revelado a esta producci?n. MARK autorizado no se activ? por el contrato de ilustraci?n-color. Consultas getDocument m?ltiples sin contador total: no se inventa una cifra.

Dificultades y atribuci?n: desviaciones gr?ficas del generador pese al prompt preservado; dos errores del operador al usar controles deshabilitados/selector incorrecto; fricci?n de coordinaci?n por identificar pesta?as mediante ?ndice, sin cambio documental; herramientas de navegador ocupadas e imports fallidos del entorno. Chromium no admit?a MP4; Chrome instalado s?. El transporte CDP produjo inicialmente un .trazo de cero bytes, conservado como evidencia fallida. Se recuperaron sin cambio los bytes del Blob emitido por Guardar proyecto, mediante observaci?n del enlace de descarga oficial; no se construy? ni edit? contenido .trazo. No se atribuye ese fallo al producto sin prueba. Advertencias iniciales del muxer nulo de ffmpeg por redondeo temporal se conservan; la decodificaci?n con base temporal del archivo no produjo errores. El texto de ayuda de exportaci?n est? desactualizado respecto al color que efectivamente contiene el MP4. No se corrigi? el producto.

Coste monetario del modelo y de imagen: no disponible en las herramientas. Evidencia: operational-log.json, nota-organizador.json, recibos oficiales, integridad-organizacion.json, integridad-reapertura.json, export-log.json, video-validation.json y files-validation.json. Prompt ?ntegro: prompt-exacto.txt. No se inici? otra producci?n. Producci?n detenida para evaluaci?n del Owner.
