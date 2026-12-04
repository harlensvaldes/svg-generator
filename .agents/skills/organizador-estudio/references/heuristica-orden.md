# Heurística de orden de dibujo humano

Guía de decisión derivada de experiencias concretas del Studio y del contrato profesional aprobado. Se adapta a personajes, animales, vegetales, minerales, objetos, vehículos y escenas; su calidad profesional general queda pendiente de evaluación. Cada imagen aporta su propia evidencia.

## Invariantes, encargo y preferencias

Conservar identidad, geometría y apariencia es obligatorio; una preferencia artística no lo relaja. Los requisitos del usuario sobre intención y orden guían el trabajo. Las siguientes heurísticas son opciones de construcción, no invariantes técnicos ni porcentajes de aprobación. Una apertura deliberada por un detalle puede cumplir el encargo; comprueba su lectura antes de corregirla.

## Principios

Aplica estos criterios dentro de la [organización jerárquica](organizacion-jerarquica.md): estrategia global, pertenencias, construcción individual y continuidad local antes de evaluar continuidad global. No son un sustituto de examinar las estructuras de cada elemento.

1. **Foco reconocible.** Decide cuándo conviene revelar el protagonista: puede ser una cara, una corola, una fachada, una relación entre figuras o una aparición gradual. No exige reconocimiento en el primer tercio ni impone el mismo inicio a todos los sujetos.
2. **Soporte y rasgos.** Una forma amplia antes que sus rasgos suele ayudar a leerlos. Por objeto aplica Principal → Interior y detalles → Microdetalle dentro de cada zona. Si la intención requiere otra progresión, elige orden manual y comprueba el resultado; no inventes una pasada para burlar esa política.
3. **Dependencias legibles.** Examina si los motivos de una parte se entienden cerca de su soporte o conviene reservarlos para otro momento. No todos los detalles necesitan esperar al contorno completo ni todos los remates van al final global.
4. **Continuidad espacial.** Resuelve primero recorridos dentro de cada estructura, luego enlaces del elemento y finalmente transiciones globales. Entre opciones compatibles con esas dependencias, elige desplazamientos y direcciones que eviten saltos innecesarios. Un salto mayor puede ser intencional; distancia mínima no es calidad artística. Mover zonas requiere aplicar la política correspondiente para cambiar la secuencia.
5. **Remate deliberado.** Escoge qué gesto deja clara la conclusión: puede ser estructura, ornamento, textura o relación final. Valora su efecto visible, sin una lista fija de partes obligadas a cerrar.

## Identificación y renombrado coherente de zonas

Los nombres deben servir al siguiente operador. Sustituye nombres genéricos por contenido observado cuando exista evidencia suficiente; si una región sigue incierta, usa un nombre descriptivo honesto y registra la duda, sin inventar anatomía.

1. Consultar pertenencias y cajas del inventario del documento vigente; contrastar con el recorrido resaltado mediante inspector integrado o visor. No ejecutar otra extracción para identificar IDs: igual recuento no prueba igualdad ni correspondencia. Sí se generan vistas SVG de ese mismo snapshot con `render`, sin extraer de nuevo ni cambiar sus trazos.
2. Nombrar cada zona por la parte reconocible del sujeto realmente observada, no por suposición ni por plantilla de otro sujeto. Convención: nombre de la parte + lateralidad o posición desde el punto de vista del espectador cuando aplique (p. ej. `Cabeza y cara`, `Copa del árbol`, `Cristal mayor`, `Rueda delantera`, `Base inferior izquierda`). Nombres cortos, en el idioma del encargo y distinguibles entre sí.
3. Una zona mixta se nombra por su contenido dominante y la mezcla se documenta en la entrega; no se inventa una parte que la zona no tiene.
4. El conjunto de nombres debe ser coherente entre sí: mismo criterio de lateralidad, mismo nivel de detalle y sin sinónimos cruzados para la misma parte.
5. Longitud y grosor pueden sugerir candidatos; verificar su función visual antes de cambiar pasada. Un fragmento corto puede ser contorno y uno largo puede ser textura.

## Lecciones verificadas

- **Los paths permanecen enteros.** Un recorrido que cruza regiones conserva toda su geometría; elegir su zona/pasada desplaza el momento de todo el recorrido. Examinarlo entero y justificar su etapa, con grupos solapados si ayudan a describir relaciones. No siempre existe una solución perfecta con los controles actuales.
- **Las propuestas son revisables.** Una textura puede quedar como main; reclasificar si su función e intención lo justifican. No usar umbrales universales ni considerar automáticamente ruido un microtrazo. No eliminarlo.
- **Revisión pertinente.** Inspeccionar primer gesto, aparición del foco, transiciones problemáticas y remate según la complejidad, no porcentajes fijos. Un huérfano o detalle prematuro requiere entender qué relación falta y si contradice el encargo. Corregir y volver a revisar solo lo afectado. Las experiencias previas son casos concretos, no certificación universal.
