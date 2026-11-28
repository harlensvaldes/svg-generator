# Diseño propuesto para proyectos `.trazo` versión 2

Estado: **diseño, no implementado**. Studio sigue guardando JSON versión 1 y
abriendo esos archivos. La versión 1 duplica datos en base64 entre capas, vistas
y ZIP; el objetivo de la versión 2 es conservar los datos necesarios una vez.

## Contenedor y contenido

Propuesta: ZIP convencional con un manifiesto JSON versionado y recursos binarios
identificados por nombres internos seguros. Ejemplo de contenido:

```text
manifest.json
source/original.png
layers/trazos.svg
layers/color-completo.png
layers/color.svg
layers/sombras.png
diagnostics/mascara.png
```

El manifiesto guardaría nombre y tipo de origen, dimensiones, ajustes actuales,
opciones de la última generación, estado de vista, formato de exportación y, para
un PNG ajustado, su rectángulo dentro del lienzo original. Solo se guardarían
los recursos existentes. El PNG recortado podría regenerarse desde el de lienzo
completo usando ese rectángulo. El ZIP de entrega podría construirse al abrir o
exportar, sin guardarlo de nuevo dentro del proyecto. La reconstrucción debe
preservar el contenido y nombres de los archivos de entrega; no se promete que
los bytes del contenedor ZIP sean idénticos, pues la compresión puede variar.

La implementación tendrá que decidir si el empaquetado se realiza localmente en
el navegador o en el servidor. Debe preservar la privacidad del flujo local y
establecer límites para tamaño descomprimido, cantidad de entradas, dimensiones,
nombres, tipos, XML e integridad. No debe extraer rutas arbitrarias al disco.

## Compatibilidad y migración

1. Detectar v1 JSON o v2 por su firma y versión antes de leer recursos.
2. Abrir v1 sin modificar el archivo original; aplicar valores predeterminados
   documentados a opciones ausentes y conservar cualquier capa válida.
3. Guardar una copia v2 únicamente después de validar los datos y completar la
   conversión. Ante un error, mantener abierta la sesión y conservar el original.
4. Rechazar versiones desconocidas con un mensaje claro, sin reemplazar la sesión.

Antes de adoptar v2 se necesitan pruebas en navegador para proyectos sin capas,
con PNG, SVG y sombras, ajustes pendientes, máscara, grosor exterior en vivo,
archivos corruptos y migración desde v1. También debe compararse el tamaño y el
contenido de las exportaciones antes y después de migrar.
