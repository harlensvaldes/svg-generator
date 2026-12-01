# formatos-boceto

Versión: **0.1.0**. Estado: **experimental**.

## Responsabilidad
Resolver geometría del lienzo y composición espacial de bocetos raster:
relación de aspecto, orientación, dimensiones, encuadre y márgenes.
La interpretación del sujeto, estilo, pose y expresión corresponde al agente.
Las variantes básica y avanzada pertenecen exclusivamente a trazostudio-magenta
en la integración con TrazoStudio; este skill no las define ni necesita cargarlo
para su uso autónomo. La política de evaluación pertenece al consumidor o a su
skill de validación. El coloreado definitivo queda fuera del ámbito.

## Uso sin herramientas externas
Con las instrucciones y los datos aportados se puede:
- Resolver el catálogo geométrico y detectar contradicciones aritméticas.
- Elegir orientación y encuadre conforme a prioridades explícitas.
- Aplicar 1:1 por defecto y selección automática solo por delegación.
- Proponer márgenes y una disposición espacial.
- Formular una adaptación del lienzo y declarar sus límites.

Sin acceso al archivo o a mediciones fiables no se pueden afirmar dimensiones
obtenidas, márgenes reales, contenido de píxeles ni conservación de tinta.

## Operaciones que requieren herramientas deterministas
Inspeccionar un archivo, medir su contenido, ejecutar adaptaciones, comparar
arrays y calcular hashes requiere herramientas disponibles en el entorno.
Este paquete contiene documentación: no incluye ni implementa esas herramientas.
Bibliotecas de imagen y de arrays pueden aportar primitivas; su presencia no
demuestra que exista un adaptador integrado y verificado.

## Ejemplos de entrada
- «Cuerpo completo; geometría vertical; sin formato ni selección delegada»:
  conservar el predeterminado 1:1 y planificar el encuadre completo.
- «Elige el formato; geometría horizontal con accesorio lateral»:
  considerar 4:3 e incluir el accesorio en la envolvente.
- «Entrega 1600 × 900, relación 16:9»:
  requisitos coherentes; soporte nativo del generador todavía por confirmar.
- «Entrega 1001 píxeles de ancho y 16:9 exacto»:
  declarar que no existe una altura entera exacta, sin redondear silenciosamente.
- «Original opaco 1254 × 1254; estudiar ampliación a otro lienzo»:
  proponer geometría; ejecutar solo si hay herramienta y verificación disponibles.

## Reutilización
Distribuye esta carpeta completa conservando sus rutas relativas.
Usa [SKILL.md](SKILL.md) como entrada y carga las referencias enlazadas según
la operación. No requiere una instalación completa de TrazoStudio, un proveedor
de IA, un runtime de agentes ni una ubicación de disco concreta.
El consumidor aporta la interpretación artística y, cuando proceda, conecta
herramientas deterministas con capacidades comprobadas y permisos adecuados.

## Limitaciones
Los objetivos del 5 % y 3 % están pendientes de evaluación empírica.
No se garantiza que un generador produzca el formato descrito en un prompt.
La adaptación inicial contempla RGB y RGBA completamente opaco; el escalado
queda fuera, y la deformación y el recorte de tinta están prohibidos.
El original es inmutable y cada adaptación debe producir un derivado trazable.
Producción y diagnóstico aplican la misma calidad y comprobaciones; solo difiere
la extensión de la documentación, nunca la evidencia mínima de conservación.
El skill no aprueba calidad visual, extracción ni compatibilidad de animación.
No está funcionalmente aprobado ni validado en otros entornos.
