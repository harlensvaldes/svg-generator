# Águila: grosor exterior experimental

`aguila.png` es la referencia original. `aguila-base.svg` contiene los trazos
con el grosor estimado por el motor y `aguila-bordes.svg` aplica 8 px a los
tramos que el motor aproxima como exteriores. Ambos usan umbral 55 y tinta negra.
El informe `aguila-bordes.json` registra las opciones y el número de tramos
clasificados.

La clasificación suaviza los cambios de clase muy breves para reducir cortes
entre segmentos exteriores e interiores sin eliminar geometría. Aun así, el
trazado de origen puede contener fragmentos o líneas próximas independientes.

La clasificación se ha revisado visualmente sobre las líneas centrales: las
alas y gran parte de la silueta se reconocen, pero algunos detalles próximos al
borde de la rama también se clasifican como exteriores. La referencia tiene
una marca clara en la esquina inferior; no se ha modificado el original. Revisa
los detalles y la animación antes de usar el resultado.

La importación y animación de estos archivos en VideoScribe están pendientes;
no se ha verificado su comportamiento en una versión concreta del programa.
