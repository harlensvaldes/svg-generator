# Progreso: transferencia de colores planos

## Preparacion — 2026-11-30

- Worktree `.worktrees/flat-color-transfer`, rama `feat/flat-color-transfer`, base `8d7f636`.
- Decision de interfaz actualizada: entrada en la pestana Color, tambien antes de generar trazos.
- Linea base: 230 pruebas Python y 124 pruebas Node, todas aprobadas.
- Boceto `boceto.png`: SHA-256 `c6389450fc337ee8cffbdac0207d340dabdccaf7fffd1a6d6372f5c2c3b379f8`.
- Referencia `boceto-color.png`: SHA-256 `e46db6c699160f6209ff0811468b7604dbce32a5cae170ab8b096d8686e56c8e`.
- Probe diagnostico en 1254 x 1254: 260852 pixeles de tinta del trazador, 402598 protegidos por magenta conservador y 141746 protegidos fuera de esa mascara; 27 componentes interiores, 22 con al menos 25 pixeles. Esto no valida la calidad semantica de la segmentacion.
- Superposicion visual: hay desviaciones entre contornos de las dos imagenes y franjas/texturas en la referencia sin limites equivalentes en el boceto. El soporte diagnostico de bordes de identidad a 8 px fue 0,973; no garantiza correspondencia cromatica ni semantica.
- Ejecucion local del probe: 0,935 s y 90 084 228 bytes de pico medido por tracemalloc para el par real; 1,183 s y 220 660 036 bytes para un caso sintetico de 2000 x 2000. Son mediciones del probe, no limites ni garantias del motor futuro; tracemalloc no sustituye memoria RSS del proceso.
- Mapas y superposicion generados en `experiments/evidence-studio-editor/flat-color-probe/`, ignorados por Git. Los originales permanecen intactos.

## Estado

La base de regiones conserva los componentes sin pixeles editables, protege la tinta magenta y valida barreras y limites. Pasan 12 pruebas sinteticas de regiones; se debe seguir probando la funcion durante su integracion y verificar en particular el diagnostico individual de barreras multiples.

La propuesta de colores incorpora registro por escala y traslacion, cuantizacion, deteccion de contornos oscuros y estados de revision; pasan 10 pruebas sinteticas. En el par real produce 27 regiones, soporte geometrico 0,9732, 15 propuestas y 12 regiones para revision; dos ejecuciones produjeron el mismo hash. Las cifras no certifican la calidad visual de los colores. La composicion y la API ya estan iniciadas; la interfaz y la persistencia siguen pendientes. La entrada acordada se situara en la pestana Color, incluso antes de generar trazos.

## Composicion experimental

La composicion genera PNG compuesto, PNG transparente y SVG de rellenos por region; valida decisiones, hash de propuesta y conservacion RGBA. Una prueba diagnostica con el par real, confirmando programaticamente todas las propuestas incluso las dudosas, arroja cero cambios en pixeles protegidos y fuera de permiso. Esto no es una revision humana ni una salida final aprobada. La inspeccion visual muestra halos claros y ruido blanco abundante dentro de los rellenos, consecuencia de conservar los pixeles originales no autorizados: es una limitacion visible que requiere revision de producto y no debe ocultarse ni declararse resuelta. La API permite analizar, generar y exportar tras recalcular la propuesta y validar las decisiones. Pasan 31 pruebas del nuevo motor y API, 23 de Studio y 12 de grupos de color. La interfaz sigue pendiente.

## Estado de revision en desarrollo

Se ha iniciado un modelo independiente para decisiones y una sesion de red que invalida resultados tardios tras cambios de entrada o barreras. Aun no hay interfaz visible ni conexion con el proyecto, la generacion o el historial; no se considera terminada la tarea 6. Pasaron 261 pruebas Python y 132 pruebas Node en la rama. El resultado visual del par real sigue mostrando los halos y ruido ya documentados.
