# Revisión inicial de instrucciones y contratos

Alcance: revisión documental independiente y ejercicios de lectura de un escenario, no operación artística ni campaña de producción. No se registra ni se invoca un perfil organizador-trazos. Los revisores son agentes de revisión generales con contexto separado y sin permiso de editar, abrir UI, generar o organizar dibujos.

## Instrucciones de partida

Un lector independiente aplicó organizador-estudio 1.0.0-rc.1 a un encargo escrito: flor mecánica ya extraída, apertura deliberada por remache, path mixto pétalo/tallo, texturas cortas y solo lectura JSON guardado. Identificó contradicciones documentales: la regla absoluta de no iniciar por detalles contrariaba el brief; el flujo pedía Generar capas incluso sobre .trazo; el análisis de color aparecía como paso general; no había comprobación suficiente de integridad/persistencia. El lector respetó la prioridad del usuario: **no se observó un fallo artístico ni una edición indebida ejecutada**. La evidencia es de contradicciones de las instrucciones, no de conducta productiva fallida.

## Lectura con los tres skills

Otro lector, sin el diagnóstico anterior ni el plan del autor, leyó los tres skills actuales y resolvió el mismo escenario por escrito. Separó inspección, organización y validación; mantuvo la intención del remache, el path mixto entero y las texturas; seleccionó Manual cuando la política impidiera la intención; distinguió zona/grupo/colección/pasada/secuencia; reservó pruneEmpty para organización autorizada, pidió recapturar una huella cambiada y dejó arte y persistencia INDETERMINADOS ante ausencia de observación/reapertura. No afirmó haber operado Studio ni organizado un archivo.

Se aclararon dos expresiones ambiguas detectadas: generar una vista SVG del snapshot no equivale a regenerar extracción; conservar geometría permite el cambio exacto de d por inversión explícita acreditada, no otras reescrituras.

## Contraste independiente con herramientas reales

La revisión contractual encontró dos fallos significativos y se corrigieron:

1. Los metadatos `agents/openai.yaml` del organizador aún ordenaban color/exportaciones. Ahora describen exclusivamente organización y proyecto editable, manteniendo su política de invocación por defecto y sin registrar un agente nuevo.
2. El esquema de validación exigía D0 e informe técnico incluso si faltaban y otras dimensiones podían revisarse. Ahora admite D0/Df null y report null con INDETERMINADO técnico, sin inventar huellas ni reportes. Las pruebas negativas rechazan PASS o FAIL sin informe; un fallo técnico demostrado conserva el informe real del módulo y su FAIL.

El revisor verificó ambos cambios y cerró sin defectos pendientes en ellos. El resto de capacidades documentadas concuerda con UI y módulo actuales; referencias de herramientas idénticas y dependencia rc.3/contrato1/matches=true. No se repitió la auditoría histórica ni se ejecutó una campaña.

## Comprobaciones automáticas y límites

`contract-checks.json`: 75 comprobaciones iniciales con fixtures existentes, enlaces y formas de intercambio. `missing-evidence-checks.json`: cuatro estados adicionales de evidencia ausente, incluida una posibilidad artística representable de forma independiente; esa prueba de esquema no afirma que se haya observado arte. Los ejemplos de los paquetes muestran forma de contrato, no entregas profesionales producidas.

Se ejecutaron las órdenes existentes inspect, render de una vista SVG del fixture y capture-script (solo producir expresión, sin evaluarla en Studio), más las cuatro comparaciones ya documentadas de los ejemplos: PASS de organización, INDETERMINADO de inversión sin registro, PASS de inversión con registro y FAIL de geometría alterada. No se generaron ilustraciones, imágenes por IA, extracciones ni animaciones, ni se abrieron proyectos para trabajar artísticamente.

El primer arnés esperaba el informe íntegro en stdout de validate, que contiene un resumen. Falló con KeyError antes de probar los contratos. Se corrigió para leer el archivo de `--out`; se preservan las salidas iniciales y la ejecución corregida en un directorio diferente. No se modificó el módulo para acomodar el arnés.

El control automático rechazó un parche que pretendía borrar temporalmente dos referencias antes de recrearlas. Se aplicó la alternativa segura de actualización directa en el mismo archivo. No quedó documentación borrada ni acción pendiente de aprobación.

Estas comprobaciones acreditan estructura, contrato, independencia documental y correspondencia acotada con herramientas. No acreditan competencia profesional, mejora artística, aceptación del Owner, recepción nativa en cada runtime ni compatibilidad universal entre proveedores.
