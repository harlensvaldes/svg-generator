# TS-DB-RELEASE-1.0.0-001 — Cierre y publicación del dibujante

## 1. Decisión del Owner y del arquitecto

El Owner y el arquitecto aceptan la calidad artística y la utilidad técnica de los resultados examinados en FINAL-EVIDENCE-REVIEW-001.

Se considera que dibujante-bocetos ha alcanzado un nivel de competencia profesional suficiente para su primera versión estable.

Se autoriza expresamente su promoción a 1.0.0.

Esta decisión:

- No implica que todas las futuras generaciones sean conformes.
- No modifica los dictámenes históricos de las campañas.
- No convierte resultados indeterminados en resultados aprobados.
- No certifica el coloreado ni la animación.
- No elimina la obligación de validar individualmente cada encargo.

## 2. Objetivo

Cerrar la etapa inicial de especialización de dibujante-bocetos y preparar su primera versión estable, instalable y distribuible.

No realizar nuevas investigaciones ni campañas generativas.

## 3. Versiones definitivas

Preparar las siguientes versiones, siempre que los cambios sean exclusivamente de promoción y consolidación documental:

| Componente | Versión actual | Versión objetivo |
|---|---|---|
| dibujante-bocetos | 1.0.0-rc.2 | 1.0.0 |
| formatos-boceto | 0.3.0-rc.1 | 0.3.0 |
| trazostudio-magenta | 1.0.0-rc.2 | 1.0.0 |
| validacion-boceto | 0.1.2-rc.1 | 0.1.2 |

Actualizar las referencias de dependencia, metadata, constantes de versión, documentación y pruebas correspondientes.

No modificar el comportamiento operativo de los componentes.

Si aparece una incompatibilidad material, detenerse e informar antes de resolverla.

## 4. Renderizado de comprobación

Registrar la vía de renderizado mediante PyMuPDF/MuPDF utilizada satisfactoriamente en FINAL-EVIDENCE-REVIEW-001.

Documentar su versión, disponibilidad, procedimiento y limitaciones.

No convertirla en dependencia obligatoria del skill.

El especialista podrá utilizarla cuando esté disponible, manteniendo la posibilidad de utilizar otros renderizadores aprobados.

Si no dispone de una vía de renderizado válida, deberá declarar la comprobación correspondiente como NO VERIFICADA.

No modificar el motor de extracción.

## 5. Distribución independiente

Preparar cuatro paquetes distribuibles:

- formatos-boceto-0.3.0.zip
- trazostudio-magenta-1.0.0.zip
- validacion-boceto-0.1.2.zip
- dibujante-bocetos-1.0.0.zip

Los tres skills deberán seguir siendo instalables individualmente.

El paquete del agente deberá incluir sus dependencias propias o proporcionar un mecanismo de instalación documentado y verificable.

Cada paquete deberá disponer de:

- Identidad y versión.
- README.
- Instrucciones de instalación.
- Dependencias obligatorias y opcionales.
- Capacidades.
- Limitaciones conocidas.
- Inventario de archivos.
- Manifiesto SHA-256.

No incluir credenciales, rutas privadas, archivos temporales ni expedientes experimentales innecesarios.

## 6. Documentación profesional

Preparar documentación compacta de la primera versión estable que explique:

- Qué sabe hacer el dibujante.
- Cómo solicitarle un boceto.
- Diferencias entre variante básica y avanzada.
- Formatos de publicación disponibles.
- Herramientas utilizadas.
- Autonomía de corrección.
- Validación gráfica y técnica.
- Limitaciones.
- Instalación individual de los skills.
- Instalación del agente completo.

Distinguir portabilidad documental, compatibilidad probada e integración nativa con cada entorno.

No afirmar compatibilidad universal entre proveedores.

## 7. Limitaciones conocidas

Conservar explícitamente:

- Variabilidad inherente a la generación artística.
- Posibles incumplimientos gráficos del generador.
- Dificultades locales en ojos, pestañas y detalles densos.
- Posibles irregularidades durante la extracción.
- Dependencia de herramientas visuales y renderizadores disponibles.
- Necesidad de validar cada encargo.
- Coloreado y animación fuera de la responsabilidad del dibujante.
- Zonas seguras internas pendientes de evaluación empírica.

Estas limitaciones no impiden utilizar al especialista, pero deben comunicarse cuando afecten a un resultado concreto.

## 8. Verificación de release

Ejecutar las comprobaciones pertinentes:

- Validación estructural de los tres skills.
- Pruebas unitarias existentes.
- Coherencia de versiones y dependencias.
- Integridad de los paquetes.
- Portabilidad de los paquetes individuales.
- Conservación de contratos y prompts normativos.
- Ausencia de regresiones documentales.
- Integridad de las baselines.
- Conservación de las evidencias históricas.

Verificar que las diferencias respecto a las versiones candidatas corresponden únicamente a promoción, documentación y registro de herramientas aprobadas.

No repetir las campañas de generación.

## 9. Instalación

Si las comprobaciones son satisfactorias, instalar las versiones definitivas autorizadas.

Verificar la correspondencia exacta entre los componentes instalados y los paquetes distribuidos.

Comprobar el reconocimiento nativo de dibujante-bocetos 1.0.0 en una sesión nueva, sin generar imágenes.

Si el entorno no permite realizar esa comprobación, informar de la limitación sin reutilizar evidencias de versiones anteriores como acreditación de la nueva.

## 10. Entregable

DB-RELEASE-1.0.0-001:

- Informe compacto de cierre.
- Versiones definitivas.
- Cuatro paquetes distribuibles.
- Manifiestos SHA-256.
- Documentación de instalación.
- Resultados de verificación.
- Inventario de modificaciones.
- Limitaciones conocidas.
- Registro de la decisión del Owner.

## 11. Restricciones

- Cero llamadas generativas de imágenes.
- No modificar las capacidades artísticas del agente.
- No modificar el organizador de trazos.
- No modificar el motor.
- No modificar el exportador.
- No desarrollar el colorista.
- No crear nuevos skills.
- No alterar baselines ni dictámenes históricos.
- No eliminar evidencias.
- No crear commits ni tags todavía.
- No realizar push.

Detente al finalizar y espera la auditoría final del arquitecto antes de consolidar la release en Git.