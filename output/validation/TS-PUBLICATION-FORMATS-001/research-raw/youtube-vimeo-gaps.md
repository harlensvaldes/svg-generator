

## DISCREPANCIAS Y LAGUNAS

**Discrepancias**

1. **Duracion de Shorts.** No encontre discrepancia en documentacion oficial vigente. Cuatro paginas dicen 3 minutos:
   - `support.google.com/youtube/answer/12779649`
   - `support.google.com/youtube/answer/10059070`
   - `support.google.com/youtube/answer/12921536`
   - la version en espanol de la primera
   
   No localice ninguna pagina oficial actual con el limite antiguo de 60 s. Si algun material de terceros lo cita, estaria desactualizado.
   - **Anuncios (publicitario):** `support.google.com/google-ads/answer/16041697` dice que el video puede durar hasta 3 min pero solo se reproducen los primeros 60 s en el feed, con una superposicion a los 50 s. Es contenido publicitario, no organico.
2. **Peso de miniaturas.**
   - **Organico:** 50 MB (`support.google.com/youtube/answer/72431`). Las versiones en ingles y espanol coinciden.
   - **Publicidad:** `support.google.com/google-ads/answer/13547298` dice menos de 2 MB para video y menos de 10 MB para pódcast. Recomienda 1280x720 con minimo 1280x640 y formatos JPG, GIF o PNG.
   - Son dos fuentes oficiales con ambitos distintos. Las cifras de 2 MB y 1280x720 que circulan en terceros corresponden a la especificacion publicitaria o a documentacion antigua.
3. **Peso del banner.**
   - **Ingles:** "File size: 6 MB or smaller."
   - **Espanol:** "se recomienda que sea de 6 MB como maximo". Se formula como recomendacion, no como limite duro.
   - Por eso lo clasifique como OFICIAL_RECOMENDADO.
4. **Banner: zona segura.**
   - La pagina oficial solo da 1235x338 px a la dimension minima (2048x1152).
   - No hay tabla por dispositivo ni zona oficial para 2560x1440.
   - Terceros citan 1546x423 para 2560x1440. Es escalado proporcional, no cifra oficial, y no lo incluyo.
5. **Direcciones antiguas.**
   - `answer/2972003` y `answer/2657964` ya no contienen el banner. Redirigen a "Manage your YouTube channel's profile" y no mencionan dimensiones.
   - Los datos de banner y avatar estan en `answer/10456525`.
   - `answer/2657963` devuelve 404.
6. **Pagina de bitrates (`answer/1722171`).** Empieza con "These features are only available to partners who use YouTube Studio Content Manager", aunque el contenido se presenta como recomendacion general de subida. Lo uso como recomendacion para fps y codec. En espanol (`hl=es`) la pagina redirigio a la portada de ayuda de Google y no se pudo leer. Las paginas 72431, 12779649, 6375112 y 10456525 se leyeron en espanol y coinciden con el ingles, salvo lo del banner indicado arriba.
7. **Vimeo: limites de peso.**
   - **Help Center, `About preparing video file for upload`:** aconseja no superar 200 GB y no admite mas de 24 h. No da limite duro por archivo.
   - **Cifras de planes:** el resultado de busqueda de `vimeo.com/video-uploader` (no lo abri completo) menciona cuotas semanales tipo "Basic 500MB/week". El Help Center (`...26238558836881`) describe un modelo actual con almacenamiento gestionado, con planes Free, Creator, Core, Professional, Studio y Enterprise. Descarte las cifras semanales por posible obsolescencia.
   - Un blog de terceros (UniLink) da "5 GB por archivo" y "5 TB". No lo uso.

**Lagunas (NO_VERIFICADO)**

- **Shorts organico:** no hay documentacion oficial sobre zonas seguras de la interfaz (botones laterales, titulo, descripcion). No hay resolucion recomendada en texto ni fps especifico. Los 1080x1920 son del requisito de anuncios.
  - Busque en `answer/10059070`, `answer/12779649`, `answer/12921536`, Google Ads Help (`answer/16041697` y `answer/13547298`) y una busqueda web.
  - Solo encontre las plantillas PNG de zona segura para anuncios. Las dimensiones que doy son mi medicion sobre ellas.
- **Banner:** no hay dimensiones maximas ni formatos de archivo (JPG/PNG) en la pagina oficial. Aparecen solo en terceros.
- **Foto de perfil:** no hay resolucion de subida recomendada oficial.
- **Resolucion exacta de anuncios Shorts organicos:** no existe esa especificacion; el unico texto organico es "maximum resolution of 1080p".
- **Formatos de archivo de YouTube:** la lista es oficial pero no distingue por tipo (Shorts frente a video largo); la pagina de formatos es general.
- **Vimeo, aspectos de subida:** el Help Center consultado no lista aspectos soportados en subida. Solo documenta que "all videos will be displayed at the correct aspect ratio". 9:16 y 1:1 aparecen unicamente en la pagina del editor de Vimeo. No encontre pagina de Help Center sobre reproductor vertical. El segundo intento de busqueda fallo por limite de tasa del servidor, asi que esa busqueda quedo incompleta.
- **Vimeo, formatos:** no hay lista cerrada en el Help Center. La lista "WMV, MOV, AVI, FLV, MP4" solo la vi en un fragmento de busqueda de `vimeo.com/video-uploader`, sin abrir la pagina.
- **Vimeo, miniatura:** no hay peso maximo ni dimensiones minimas.
- **Vimeo OTT:** tiene miniaturas propias (16:9 3840x2160, vertical 2:3 4000x6000), pero es otro producto y no lo incluyo como preset general.

**Notas de metodo**

- Todas las comprobaciones se hicieron el 2026-12-01 en la version en ingles, salvo donde se indica espanol.
- Las "medidas" de zona segura publicitaria las tome yo escaneando los pixeles blancos de las plantillas PNG oficiales de Google (1080x1920 y 1920x1080). Son aproximadas a ±2 px y no estan publicadas en texto.