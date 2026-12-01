# Formatos y composición

## Catálogo geométrico
| Relación | Orientación | Ejemplo aritmético en píxeles |
| --- | --- | --- |
| 1:1 | Cuadrada | 1200 × 1200 |
| 16:9 | Horizontal | 1600 × 900 |
| 9:16 | Vertical | 900 × 1600 |
| 4:3 | Horizontal | 1600 × 1200 |
| 3:4 | Vertical | 1200 × 1600 |
| 4:5 | Vertical | 1200 × 1500 |
| 3:2 | Horizontal | 1500 × 1000 |
| 2:3 | Vertical | 1000 × 1500 |
| 21:9 | Horizontal panorámica | 2100 × 900 |
| Personalizado | Según proporción | Enteros positivos compatibles |

Los ejemplos no son resoluciones predeterminadas ni capacidades del proveedor.
Conserva la etiqueta solicitada y una fracción reducida para calcular: 21:9
equivale a 7:3. Rechaza como especificación numérica valores nulos, negativos,
no finitos o dimensiones no enteras; solicita aclaración sin generar sustitutos.

## Prioridad de selección
1. Petición explícita de formato y dimensiones.
2. Destino explícito compatible con la petición.
3. Selección automática delegada por el usuario.
4. Sin lo anterior, predeterminado 1:1.

Si petición, destino u orientación se contradicen, expón el conflicto.
No cambies de formato solo por inferir la naturaleza del sujeto.
En selección delegada considera inicialmente: geometría compacta → 1:1;
vertical → 3:4; horizontal → 4:3. Justifica formatos más extremos mediante la
extensión espacial y el destino. Son preferencias pendientes de evaluación.

## Dimensiones y generador
Distingue solicitado, capacidades nativas confirmadas, obtenido y entrega.
Registra la fuente de las capacidades confirmadas; si no existe, son desconocidas.
No traslades capacidades de otro proveedor, interfaz o modo de ejecución.
Un prompt que pide un formato no confirma que se haya seleccionado un modo nativo.

Para ancho W, alto H y relación p:q, la coherencia exacta exige W*q = H*p.
Si solo hay dimensiones, su cociente define la relación. Si solo hay proporción,
no inventes una resolución obligatoria. Deduce una dimensión únicamente cuando
la otra y la proporción produzcan un entero exacto.
Mide la salida realmente obtenida cuando haya herramienta; no la deduzcas del
prompt. Registra desajustes y devuelve la limitación al agente.

## Encuadre
El agente aporta el contenido y los límites artísticos. El skill dispone ese
contenido y distingue bordes protegidos de cortes intencionales del encuadre.

| Caso | Regla espacial |
| --- | --- |
| Sujeto vertical | Proteger cabeza, pies y extremos superiores/inferiores requeridos |
| Sujeto horizontal | Proteger ambos extremos y apéndices laterales |
| Objeto compacto | Considerar su extensión completa y una colocación equilibrada |
| Cuerpo completo | Incluir todos los extremos requeridos por el agente |
| Busto o retrato | Proteger cabeza y accesorios; registrar el corte inferior deliberado |
| Plano americano | Usar el límite inferior resuelto por el agente |
| Primer plano | Identificar las partes que pueden quedar fuera de campo |
| Accesorios sobresalientes | Usar la unión espacial del sujeto y sus accesorios |
| Varios sujetos | Tratar el grupo conjuntamente y conservar separaciones intencionales |

No deduzcas el número de sujetos mediante componentes conectados de una máscara.
Un encuadre parcial previsto al dibujar no autoriza a recortar tinta ya generada.

## Márgenes experimentales
Objetivo inicial exterior por borde protegido: 5 % de W en izquierda/derecha y
5 % de H en superior/inferior. Separación inicial entre sujetos que deban verse
independientes: 3 % del lado menor del lienzo. Para expresarlos en píxeles
enteros usa redondeo hacia arriba y conserva también el objetivo porcentual.

Son objetivos compositivos experimentales, no umbrales de aprobación validados.
En un borde con corte intencional no exijas margen de cuerpo completo.
Incluye accesorios dentro de la envolvente protegida y registra excepciones
solicitadas por el usuario sin presentarlas como validación técnica.

Registra objetivo y medida real por separado, con dimensiones de referencia.
Una caja de máscara ayuda a medir, pero puede omitir tinta tenue y no sustituye
la inspección. Sin herramientas o medidas fiables, el margen real es «no medido».
La evaluación posterior debe estudiar extremos, ocupación, espacio vacío y
resultado de extracción en muestras variadas. La política de dictamen es externa.
