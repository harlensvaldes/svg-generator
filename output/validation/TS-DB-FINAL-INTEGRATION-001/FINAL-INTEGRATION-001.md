# FINAL-INTEGRATION-001 — propuesta preparada para aprobación

**Estado: STAGING, no instalado.** El arquitecto aceptó el diseño; el mandato condiciona la ejecución a la aprobación del Owner. No se ha recibido esa aprobación explícita para la instalación. Esta propuesta, sus pruebas, diferencias y paquete permiten revisarla antes de decidir. La RC2 no tiene aprobación funcional ni es versión definitiva.

## Cambios preparados

- Contrato cromático: se mantiene la solicitud exacta en los prompts y se propone aceptar resultados no exactos únicamente con evidencia suficiente para la finalidad evaluada. Los requisitos explícitos del usuario siguen vinculando; no se inventan umbrales universales ni se normaliza color. Se mantienen detalle, continuidad, separación, prohibiciones de relleno y originales.
- Adaptador: se revisó el candidato anterior; el recurso en `formatos-boceto/scripts/canvas_adapter.py` exige `--max-pixels` positivo y comprueba `W*H` antes de reservar el lienzo. Usa creación exclusiva, verifica píxeles, blanco, proporción entera y PNG codificado/escrito, y registra procedencia. No escala, deforma ni recorta.
- Render: se documenta el uso de vías aprobadas disponibles, incluso secuenciales; sin render, SVG NO VERIFICADO. No se adopta desactivar el sandbox ni se incorpora infraestructura.
- Agente: se prepara 1.0.0-rc.2 con las versiones de dependencias y la capacidad del adaptador. Se conservan planificación, adaptación de prompts, inspección, autonomía, autocorrección y comunicación; no se amplían responsabilidades a coloreado o animación.

Las copias propuestas están en [staging](staging/). [Diff completo](complete.diff) · [adaptador](staging/.agents/skills/formatos-boceto/scripts/canvas_adapter.py) · [pruebas](staging/.agents/skills/formatos-boceto/tests/test_canvas_adapter.py).

## Versiones candidatas

| Componente | Versión |
|---|---|
| dibujante-bocetos | 1.0.0-rc.2 |
| formatos-boceto | 0.2.0-rc.1 |
| trazostudio-magenta | 1.0.0-rc.2 |
| validacion-boceto | 0.1.2-rc.1 |

El adaptador requiere Python y Pillow. Solo admite PNG de una imagen RGB o RGBA opaco, sin orientación no trivial ni metadatos de transparencia o gestión cromática; no garantiza conservar otros metadatos. No admite dimensiones fijas, alineación óptica ni recorte. El presupuesto es un parámetro de recursos por ejecución, no una tolerancia gráfica universal. Si falla escritura, un archivo parcial puede necesitar revisión; no se sobrescribe ningún destino existente.

## Verificaciones

- [Pruebas unitarias](unit-tests.txt): cinco pruebas correctas, incluidos formatos horizontal, vertical y cuadrado, preservación, no sobrescritura, entradas no soportadas, reproducibilidad y límite de salida. El test de límite comprueba con un mock que el rechazo ocurre antes de `Image.new`, y verifica aceptación en el límite exacto.
- El adaptador propuesto procesó P06 con límite 1.587.600: 941×1672 → 945×1680, offset `(2,4)`, márgenes `(2,4,2,4)`; hash del derivado `f2f742cf8dcf7ac17e196ba8e34e76ab93fd3f038bf2f3c2701ae401bdb70c3b`, igual al experimento previo. El original conserva el hash `b1f030e688bd60369201c3be49c97d6f05fbdb97bb7f0b387b31bf495afee3c9`.
- Los tres skills pasan `quick_validate.py`, el TOML se analiza correctamente y las versiones declaradas coinciden con las dependencias del agente. Se revisó la coherencia de las referencias afectadas; la validación estructural no demuestra comportamiento del agente. Los tres archivos de prompt permanecen byte a byte iguales a los activos.
- [Registro de verificación](verification.json) y [hashes protegidos](protected-hashes.json): se comprobaron 102 archivos protegidos antes y después de construir el paquete, incluidos motor, baselines, agente y skills activos y once originales. Esto acredita la conservación durante la construcción registrada; no afirma una comparación con un estado anterior a este mandato.
- ZIP comprobado contra [manifiesto SHA-256](manifest.json), nombres y contenido. No se ha realizado generación, ensayo funcional integrado ni nueva prueba de render; permanece la limitación anterior de render con sandbox.

## Distribución y autorización

[Paquete RC2 preparado](dibujante-bocetos-1.0.0-rc.2-staged.zip) · [SHA-256 del paquete](dibujante-bocetos-1.0.0-rc.2-staged.zip.sha256):

`c442be0ead089f1655f3d8b1816d65bf6a4e967676e363f17e14f648fdb25e2f`

Antes de instalar, comparar de nuevo los hashes activos con el inventario protegido y detenerse ante cambios concurrentes; después instalar exactamente los archivos revisados, verificar su integridad y conservar los existentes sin eliminar archivos ajenos. El paquete no equivale a aprobación funcional. No hubo cambios activos de skills, agente, motor, contratos o baselines; no hubo llamadas generativas, commits ni promoción definitiva.
