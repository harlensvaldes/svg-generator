

## DISCREPANCIAS Y LAGUNAS

**Discrepancias entre fuentes oficiales**

1. **Pinterest, peso de imagen.** `help.pinterest.com/en/article/review-pin-specs` indica "Web: 20 MB maximum; Android and iOS: 1 GB recommended". `help.pinterest.com/en/business/article/pinterest-product-specs` indica para el anuncio de imagen estándar "Desktop 20 MB, In-app 32 MB". El máximo en app para Pin orgánico no está bien definido.
2. **Pinterest, formatos de imagen.** Pin orgánico: BMP, JPEG, PNG, TIFF, WEBP. Anuncio de imagen estándar: solo PNG o JPEG. Carrusel y collections: PNG o JPEG.
3. **Pinterest, duración de video.** Pin orgánico: 4 s a 5 min. Anuncios de video estándar y collections: 4 s a 15 min. Idea ads: máx. 5 min. Showcase y Quiz: 3–60 s.
4. **Pinterest, zona segura inferior.** Pin orgánico: 790 px. Idea ads: 440 px. Los demás márgenes (270/65/195) coinciden. Ninguna página declara el lienzo base, que se infiere de 1080x1920 en vídeo a pantalla completa.
5. **Pinterest, ratio de video.** Orgánico: lista 9:16, 1:2, 2:3, 3:4, 4:5, 1:1. Anuncios: "Shorter than 1:2 (width:height), taller than 1.91:1". Esa redacción es ambigua o contradictoria con 1:2 como valor admitido. Collections recomienda 1:1, 2:3 o 9:16 (sin 4:5); max-width collections admite 1:1 o 16:9.
6. **Pinterest, 2:3 y 1000x1500.** Figura solo en la ficha de anuncios como recomendación para imagen estándar. La ficha orgánica no declara ratio de imagen. Se asume que aplica al Pin orgánico, porque la ficha de anuncios dice que el formato puede generar impresiones orgánicas.
7. **X, duración y peso de video (docs.x.com).** Default 20 min / 8 GB (Post). Premium 125 min / 16 GB. Blogs de terceros citan help.x.com con 140 s / 512 MB (default) y hasta 4 h (Premium). No pude abrir help.x.com (403) para resolverlo. `docs.x.com` es la única fuente oficial verificada. Los 140 s / 512 MB oficiales de docs.x.com corresponden solo a `dm_video`.
8. **X, resolución máxima, contradicción interna en docs.x.com.** La sección "Recommended" dice que los suscritos pueden subir 1080p. La sección "Advanced" dice "Dimensions: must be between 32x32 and 1280x1024". Un tercero cita 1920x1200 en un tope de subida web, sin fuente oficial.
9. **X, GIF.** El límite oficial de 15 MB no distingue móvil y web. Los terceros dicen 5 MB en móvil, pero no hay fuente oficial verificada.
10. **PowerPoint 16:9 en otra localización.** El snippet zh-cn de Microsoft da "25.37 cm x 14.27 cm" para On-screen Show (16:9). La página en-gb da 10 in x 5.625 in = 25.4 x 14.288 cm. Diferencia menor de redondeo. La tabla de límites personalizados (1 in = 120 px, 56 in = 720 px) es internamente inconsistente.

**Lagunas, NO_VERIFICADO**

- **Reddit orgánico.** `support.reddithelp.com` devolvió 403 en todos los intentos, incluso con User-Agent de navegador. Sin formato, peso, duración, ratio ni resolución oficial para posts. Solo se obtuvo, por snippet de buscador, el límite de video en comentarios: ≤3 min, <1 GB, mín. 2 s, mín. 50x50 px. Datos de terceros (hasta 20 MB; 15 o 30 min; 4000x4000 px) no verificados y no usados.
- **Reddit anuncios de video.** Los datos de `business.reddithelp.com` proceden solo de snippets del buscador (la página renderiza vacía por JavaScript). La ficha de imagen sí se leyó en `business.reddit.com`.
- **Reddit, anuncios de imagen.** La ficha de `business.reddit.com` dice 3 MB. Un tercero cita 20 MB, sin fuente oficial.
- **X, ayuda y anuncios.** `help.x.com` y `business.x.com` devolvieron 403. No se verificaron: foto de perfil, cabecera, ratio de una foto en el Post (2:1 a 3:4), ni especificaciones de anuncios. Los terceros indican perfil 400x400 / 2 MB y cabecera 1500x500; no verificados.
- **WhatsApp Status.** Sin dato oficial verificado: `faq.whatsapp.com` redirige a error. Los blogs de terceros se contradicen (60 s frente a 90 s). Marcar NO_VERIFICADO en todos los campos.
- **Pinterest.** Sin fps, resolución mín./máx., peso máximo del Pin de video orgánico, dimensiones de portada de tablero ni límites mín./máx. de imagen. Tampoco se verificó una página oficial de Pinterest que describa en detalle el formato actual unificado de "Pin" tras la desaparición de Idea Pins. La referencia usada (comunidad de negocio) llegó solo por snippet.
- **Google Slides.** La ayuda oficial no publica pulgadas ni píxeles de los presets 16:9 y 4:3. Los valores de terceros (10 x 5.625 in; 10 x 7.5 in; 9144000 x 5143500 EMU) no son oficiales.
- **PowerPoint.** Sin píxeles oficiales para presets Widescreen o Standard.
- **GIF89a.** La especificación W3C no escribe "65535" ni "256 colores" literalmente. Se derivan de campos de 2 bytes sin signo y de la fórmula 2^(N+1) con N de 3 bits.
- **H.264.** No se consultó ITU-T H.264 ni ISO/IEC 14496-10. La regla de dimensiones pares se apoya en el código de x264 (espejo GitHub, no el repositorio oficial de VideoLAN) y en la documentación de ffmpeg, que no enuncia la regla como tal.
- **SVG 2.** Está en estado Candidate Recommendation Snapshot (06 Oct 2026), no Recommendation.