---
name: videoscribe-svg
description: Use when creating, converting, repairing, or reviewing SVG artwork for VideoScribe, especially centerline drawings with stroke width, double outlines, handwriting, or drawing-order problems.
---

# SVG para VideoScribe

Genera SVG estáticos con recorridos que una mano pueda seguir. VideoScribe ejecuta la animación; el archivo describe geometría, apariencia y secuencia.

El perfil base del proyecto son líneas centrales con grosor, simples y ordenadas. Aplica también estas reglas al diseñar o revisar el motor de conversión. Los rellenos con guías son una variante explícita, no el resultado predeterminado.

## Preparar la conversión

- Examina la imagen y las instrucciones: trazos, fondo, transparencia, texto y zonas rellenas. Conserva el original.
- Usa la versión de VideoScribe indicada. Si falta, registra «versión no indicada»; pide el dato cuando sea necesario para reproducir un problema.
- Para fotografías, sombras o grandes áreas rellenas, explica la transformación necesaria antes de descartar contenido. No presupongas un soporte que el motor todavía no demuestra.
- Lee el [contrato técnico](references/contrato-svg.md) antes de exportar; consulta sus variantes solo cuando correspondan.

## Construir recorridos

1. Separa trazos y fondo; limpia ruido conservando detalles intencionales y huecos.
2. Extrae o dibuja el centro de cada trazo. Un esqueleto es un resultado intermedio: reconstruye extremos, cruces, curvas y grosor.
3. Conserva líneas abiertas y bucles. Separa los movimientos que requieren levantar el lápiz; evita conexiones inventadas y retrazados innecesarios.
4. Simplifica con una tolerancia explícita, preservando forma y conectividad. Usa grosor positivo, uniforme por trayectoria, configurable o estimado.
5. Ordena y orienta los recorridos. Respeta prioridades del usuario; usa continuidad geométrica como aproximación cuando no haya instrucciones. La imagen terminada no conserva necesariamente el orden original.
6. Exporta los caminos en esa secuencia, con atributos explícitos y dimensiones según el contrato. Comprueba de nuevo el orden después de optimizar.

Para escritura, reconstruye el gesto central de las letras. Convertir texto a contornos conserva su silueta, pero no proporciona el recorrido de escritura.

## Comprobar y entregar

| Comprobación | Evidencia que permite declarar |
| --- | --- |
| XML, geometría y perfil de trazos | Estructura comprobada, indicando los controles ejecutados |
| Renderizado del SVG final | Apariencia comprobada en el visor utilizado |
| Simulación de recorridos | Secuencia comprobada en ese simulador |
| Importación y reproducción reales | Comportamiento comprobado en la versión probada de VideoScribe |

Entrega el SVG, las opciones relevantes y el resultado de las comprobaciones realizadas. Si no hay acceso a VideoScribe, indica «Importación y animación en VideoScribe pendientes». Una vista correcta en el navegador no acredita ese comportamiento.

En revisiones, identifica el problema concreto y la corrección propuesta. En generación, comprueba también duplicados, fragmentos, saltos y recortes. Describe las limitaciones observadas sin prometer compatibilidad universal.
