

DISCREPANCIAS Y LAGUNAS

**Acceso a las fuentes**
- `help.instagram.com` y `facebook.com/help|business` no se pueden leer con fetch directo (HTML vacío o error 400). Las leí renderizadas en navegador.
- La página de Instagram "Image resolution of photos" (`1631821640426723`) se leyó bien. La de la Ads Guide, `/business/ads-guide/update/...`, y la de zona segura, `/business/help/980593475366490`, también.

**Discrepancias entre fuentes oficiales**
1. **Duración de Reels en Instagram.**
   - Ayuda de Instagram (`2720958398006062`): hasta 20 min en la app.
   - API (`ig-user/media`): 3 s a 15 min.
   - Anuncios Reels (Ads Guide): 0 s a 15 min.
   - Instagram dice además que los reels de más de 3 min no se recomiendan a audiencias nuevas.
2. **Rango de ratio de fotos en feed de Instagram.**
   - Ayuda: 1.91:1 a 3:4 (altura 566-1440 con 1080 de ancho).
   - API: 4:5 a 1.91:1, así que 3:4 no es publicable por API.
   - Anuncios de feed: mínimo 400x500 (4:5), máximo 191x100.
3. **Fotos de Instagram: 1080 vs 1440 de ancho.** La ayuda dice hasta 1080 px de ancho; la API admite hasta 1440.
4. **FPS de Reels de Instagram.** La ayuda pide mínimo 30 fps; la API admite 23-60.
5. **Duración de anuncios en Stories.**
   - Instagram Stories (video): 1 s a 60 min.
   - Facebook Stories (video): 1 s a 3 min.
   - Carrusel en Instagram Stories: 1-15 s por video.
   - Story orgánica por API: 3-60 s.
6. **Carruseles.**
   - Orgánico: hasta 20 elementos. Anuncios: 2 a 10 tarjetas.
   - En anuncios de feed de Instagram, los carruseles con video solo admiten 1:1; los de solo imágenes recomiendan 4:5.
7. **Portada de Página de Facebook, inconsistencia dentro de la misma página oficial.** Dice 16:9 en escritorio y 2.4:1 en móvil, pero también recomienda 851x315, que es 2.70:1.
8. **Video ads en el feed de Instagram.** El video recomienda 9:16 a 1080x1920 y la imagen 4:5 a 1440x1800.
9. **Zona segura.** Todas las páginas de Ads Guide que leí dicen 14% superior, 35% inferior y 6% a cada lado. Ninguna dijo 20% inferior ni "250 px". La ayuda de Meta sobre zona segura no da porcentajes y recomienda dejar libre el 40% inferior en anuncios Reels con descargos legales.

**Zonas seguras: solo para anuncios**
- Las zonas seguras oficiales existen solo para anuncios (Ads Guide y Business Help). No hallé ninguna zona segura orgánica oficial en Instagram ni en Facebook.
- Presentar 14/35/6 como orgánico sería una extrapolación mía, no un dato de Meta.
- Los píxeles sobre 1080x1920 que di (269/672/65) son aritmética mía, no cifras oficiales.

**Lagunas (NO_VERIFICADO)**
- Instagram, resoluciones recomendadas de Reels orgánicos y Stories orgánicas. 1080x1920 no aparece en ninguna página oficial leída. Solo hay 1440x2560 para anuncios, 9:16 recomendado por la API y ancho máximo 1920.
- Instagram, relación y duración máxima de Stories orgánicas en la app. La ayuda no los da. Solo hay una mención indirecta a "videos de más de 60 segundos" y los 60 s de la API.
- Instagram, 1:1, 4:5 y 16:9 no se nombran como tales en la ayuda del feed. Su validez es inferencia por el rango, salvo "square" en la ayuda de carruseles.
- Instagram, cuadrícula de perfil 3:4. No hay documentación oficial en `help.instagram.com`, `creators.instagram.com` ni `developers.facebook.com`. Solo hay fuentes de terceros. No revisé el post de Mosseri ni el blog de Instagram.
- Instagram, tamaño de foto de perfil. Las páginas de ayuda `557544397610546` y `583107688369069` no dan dimensiones.
- Facebook, Stories orgánicas de la app (solo hay doc de API) y relaciones de imagen/video orgánicos en feed.
- Facebook, foto de perfil personal. Tampoco encontré especificación oficial.
- Facebook, 820x312 y 640x360 para la portada. Solo aparecen en terceros. Alguna fuente tercera atribuye a Business Help un "170x170 / 128x128" para la foto de perfil, que no pude confirmar.
- Facebook Reels ads, página propia en Ads Guide. Los slugs `video/facebook-reels` y `video/facebook-reel` dieron 404. La página de zona segura menciona "Facebook in-stream reels" sin porcentajes.
- No leí la doc de API de Facebook Page Photos/Feed ni la guía de aspect ratios de anuncios.