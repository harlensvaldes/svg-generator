

## DISCREPANCIAS Y LAGUNAS

**Metodo y accesibilidad**
- Las paginas de `support.tiktok.com` y `creator-academy` son JS (SPA) y `web_fetch` no devuelve contenido. Las lei con navegador headless. `support.tiktok.com/en/...` redirige a `www.tiktok.com/support/faq_detail?id=...`.
- `businesshelp.snapchat.com` tambien es JS y la lei con navegador. Las cifras de zonas seguras de Snap y LinkedIn estan solo en diagramas; las lei en captura de pantalla.
- Las zonas seguras de TikTok In-Feed las medi en el PNG oficial del zip (`In-Feed/Feed.png`, 2880x5120). El PNG no trae leyenda textual, asi que la asignacion de color a zona es inferida.
- No analice el zip de safe zones de TopView (apertura y in-feed). Los zips de anchor y RTL de In-Feed tampoco.
- LinkedIn: no consulte las especificaciones de anuncios en business.linkedin.com ni la Images API de Microsoft Learn. Solo consulte la Videos API.
- Todo lo que aparece como NO_VERIFICADO se busco en las URLs oficiales indicadas en cada dato.

**Discrepancias entre fuentes oficiales**
1. **Portada de pagina LinkedIn: 1512x256 frente a 4200x700.** `linkedin.com/help/linkedin/answer/a570368` y `a563309` (pagina "Image specifications for your LinkedIn Pages", "Last updated: 3 months ago") muestran hoy 1512x256 (minima y recomendada). Los resultados de busqueda cacheados de la misma pagina en mayo-julio 2026 mostraban 4200x700. Terceros citan 1128x191 como tamano renderizado. Usar 1512x256 como vigente y avisar de que hubo cambio.
2. **Duracion maxima de video LinkedIn.**
   - `a7486279` (Share videos, "Last updated: 2 years ago"): 15 min.
   - `a1311816` (Video specs for Pages, "Last updated: 4 years ago"): 10 min.
   - Microsoft Learn Videos API (`learn.microsoft.com/en-us/linkedin/marketing/community-management/shares/videos-api?view=li-lms-2026-07`, "Last updated on 2026-03-02"): 3 s a 30 min, 75 KB a 500 MB, solo MP4. En esa misma pagina, el parrafo sobre multipart dice 'Maximum allowed Videos size is 5GB' (contradice 500 MB).
   - No hay fuente que resuelva cual manda. Para el producto, 15 min con 5 GB es lo mas permisivo en la pagina de usuario. Para API, 30 min y 500 MB.
3. **MOV en LinkedIn.** `a1311816` dice 'We no longer support AVI, QuickTime, or MOV files'. `a570128` ("Media file types supported", 2 months ago) lista MOV como soportado en desktop, iOS y Android. Prevalece la mas reciente (`a570128`).
4. **Zona segura de Snap Ads, tres cifras oficiales.**
   - `safe-zones` (diagrama): 10% superior, 6% laterales, 35% inferior (45% y 15% en la columna de iconos derecha), equivalente a 192 px sup y 672 px inf sobre 1920.
   - `snap-ads-practices` (texto): 150 px superior, 330 px inferior.
   - `commercial-specs`: 150 px arriba y abajo.
   - El diagrama es lo mas restrictivo y el mas reciente; usarlo como zona unica de anuncios.
5. **Duracion maxima de Snap organico.**
   - Web uploader (`help.snapchat.com` 7012310003348 y businesshelp `public-profiles-content-web`): 5-60 s.
   - API Public Profile (`developers.snap.com`): 5-300 s.
   - Newsroom 2024 (anuncio, sin ficha tecnica): crear 3 min, subir 5 min.
   - Ayuda de Spotlight en app: solo minimo 5 s, sin maximo.
6. **Duracion de subida TikTok.**
   - Help Center: 60 min por app.
   - API: 3, 5 o 10 min segun cuenta.
   - Studio web (Creator Academy, "Last updated: Jan 14, 2026"): 60 min y 30 GB.
   - Terceros citan 30 min en la pagina de ayuda de Studio web, que no pude verificar (la pagina de ayuda de TikTok Studio que lei no contiene cifras de duracion).
   - Los contextos distintos no son contradictorios.
7. **Formatos de imagen de TikTok.** La API de organico admite JPEG y WebP. El carrusel de anuncios admite JPG y PNG. Son contextos distintos y no se deben mezclar. En la app de organico no hay lista oficial.

**Lagunas (NO_VERIFICADO)**
- **TikTok**
  - Relacion, resolucion, peso y bitrate oficiales de video organico en la app. 9:16 y 1080x1920 para organico son convencion.
  - Relaciones, resoluciones y formatos para fotos de carrusel en la app. Solo existe el limite de 35 fotos.
  - Dimensiones oficiales de portada mas alla de la recomendacion de Creator Academy.
  - Recomendacion de resolucion de foto de perfil. Solo existe el minimo de 20x20 px.
  - Zona segura oficial organica. Solo existe para anuncios (In-Feed y TopView) y es un grafico, no texto.
  - Cifras de terceros que NO coinciden con lo medido en el zip oficial: sup 130, inf 484, der 140, izq 44. No usarlas.
- **LinkedIn**
  - Resolucion recomendada por formato de video: horizontal, cuadrado y vertical. Solo hay rangos y ratio 1:2.4-2.4:1.
  - Zona segura de video horizontal y cuadrado.
  - Zona segura numerica de los banners de perfil personal y de pagina de empresa.
  - Tamano de pagina del PDF para carrusel de documentos.
- **Snapchat**
  - Resolucion recomendada, fps, formato y peso para Snap/Story/Spotlight organico en la app.
  - Zona segura organica.

**Seguimientos sugeridos**
- Descargar y analizar el zip de TopView de TikTok.
- Verificar visualmente la leyenda de colores del PNG de TikTok, o pedir los PDFs oficiales en Ads Manager.
- Consultar los specs de video ads de LinkedIn en business.linkedin.com.
- Consultar la Images API de Microsoft Learn.