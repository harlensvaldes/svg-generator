# Ejemplos

Cuatro proyectos mínimos de seis trazos (rectas, una curva, una pupila con arcos, un polígono cerrado y un arco elíptico) y un registro de inversiones. Se generan con `node scripts/build-examples.cjs` y sirven para probar las órdenes sin un proyecto real.

| Archivo | Contenido |
|---|---|
| `original.trazo` | Documento inicial (D0), sin zonas. |
| `organizado.trazo` | Dos zonas, pasadas, dos grupos solapados y orden «Por objeto». |
| `organizado-con-inversion.trazo` | Lo mismo, con `s-cubic` invertido. |
| `inversiones.json` | El evento que acredita esa inversión. |
| `alterado.trazo` | Como `organizado.trazo`, con `s-poly` desplazado un píxel. |

Desde la carpeta del módulo:

```powershell
# Reorganización legítima: PASS (código 0)
node bin\trazos.js validate --d0 examples\original.trazo --df examples\organizado.trazo

# Inversión sin registro: INDETERMINADO (código 2)
node bin\trazos.js validate --d0 examples\original.trazo --df examples\organizado-con-inversion.trazo

# La misma inversión con su registro: PASS (código 0)
node bin\trazos.js validate --d0 examples\original.trazo --df examples\organizado-con-inversion.trazo --inversions examples\inversiones.json

# Cambio geométrico: FAIL (código 1), con el trazo afectado y el diagnóstico «TRASLACION»
node bin\trazos.js validate --d0 examples\original.trazo --df examples\alterado.trazo --out resultado.json

# Inventario y vistas
node bin\trazos.js inspect examples\organizado.trazo --out inventario.json --csv inventario.csv
node bin\trazos.js render examples\organizado.trazo --out mapa.svg --labels all --label-text id --color-by zone --markers all
node bin\trazos.js render examples\organizado.trazo --out ojo.svg --zone Ojo --frame focus --labels focus --route
```

Los archivos de salida de estos ejemplos (`resultado.json`, `inventario.json`, `inventario.csv`, `mapa.svg`, `ojo.svg`) se escriben en la carpeta actual; ninguna orden modifica los ejemplos.
