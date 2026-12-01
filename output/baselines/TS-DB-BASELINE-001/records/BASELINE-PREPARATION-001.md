**BASELINE-PREPARATION-001 — TS-DB-BASELINE-001**  
Fecha: **1 de diciembre de 2026**.  
Estado: **preparación completada; congelación no ejecutada; agente pendiente de aprobación del Owner**.

La baseline propuesta conserva la configuración, los resultados y los fallos de la batería experimental. **Permite recuperar los mismos archivos; no garantiza regenerar imágenes idénticas**, porque no hay una semilla ni una versión fija del generador documentadas.

No he modificado archivos, ejecutado pruebas, generado imágenes, creado ramas o commits ni realizado limpieza.

**1. Estado Git**

Repositorio: `C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio`.

| Elemento | Estado comprobado |
|---|---|
| Rama | `main` |
| HEAD | `ce2a1a2ab137864eea2f07fc43aa514aa2fb888f` |
| Upstream | `origin/main` |
| Divergencia local registrada | `+0 / -0` |
| Cambios preparados en el índice | Ninguno |
| Archivos versionados modificados | 12 |
| Archivos sin seguimiento | 29 |
| Borrados registrados | Ninguno |

La divergencia se comprobó contra la referencia local de `origin/main`; **no se realizó fetch**.

Los 12 archivos modificados son:

```text
studio/static/flat-color-state.js
studio/static/flat-color-workspace.js
studio/static/index.html
svg_generator/flat_color.py
svg_generator/flat_color_reference.py
svg_generator/flat_color_regions.py
tests/browser/flat_color.py
tests/browser/paint_export.py
tests/flat_color_state.test.cjs
tests/flat_color_workspace.test.cjs
tests/test_flat_color_regions.py
tests/test_flat_color_render.py
```

Los 29 archivos sin seguimiento se distribuyen así:

| Grupo | Cantidad |
|---|---:|
| Configuración del agente y skill magenta | 7 |
| Entregas de las seis pruebas | 17 |
| Imágenes de la taza inicial | 2 |
| Plan y especificación del coloreado automático | 2 |
| `tests/test_flat_color_quality.py` | 1 |

Los cinco archivos sin seguimiento que quedan fuera del núcleo experimental son:

```text
output/imagegen/prueba-dibujante-taza-basic-20261201-116ae373.png
output/imagegen/prueba-dibujante-taza-basic-20261201-bcd1d74e.png
docs/superpowers/plans/2026-12-01-flat-color-auto-apply.md
docs/superpowers/specs/2026-12-01-flat-color-auto-apply-design.md
tests/test_flat_color_quality.py
```

El último se propone conservar separadamente como referencia técnica.

Git mostró una advertencia de acceso denegado al archivo global `C:/Users/cvaldes/.config/git/ignore`. El inventario anterior corresponde a lo que Git pudo enumerar; no constituye un inventario de todos los archivos ignorados del disco.

**2. Archivos que forman la configuración**

| Archivo | Función | Estado Git |
|---|---|---|
| [.codex/config.toml](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/.codex/config.toml>) | Registro del especialista | Sin seguimiento |
| [.codex/agents/dibujante-bocetos.toml](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/.codex/agents/dibujante-bocetos.toml>) | Instrucciones del agente | Sin seguimiento |
| [.agents/skills/trazostudio-magenta/SKILL.md](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/.agents/skills/trazostudio-magenta/SKILL.md>) | Procedimiento de bocetos | Sin seguimiento |
| `references/common-prompt.md` | Plantilla común | Sin seguimiento |
| `references/basic-variant.md` | Variante básica | Sin seguimiento |
| `references/advanced-variant.md` | Variante avanzada | Sin seguimiento |
| `references/validation.md` | Criterios de inspección | Sin seguimiento |

Las cuatro referencias están bajo `.agents/skills/trazostudio-magenta/`.

También existe una dependencia documental externa efectivamente leída durante las pruebas:

[imagegen/SKILL.md](<C:/Users/cvaldes/.codex/skills/.system/imagegen/SKILL.md>).

Debe conservarse una copia de ese archivo concreto para evitar depender de futuras actualizaciones del skill global. No se propone copiar toda la configuración de Codex.

No he localizado tests automatizados específicos del constructor de prompts o de la aceptación del agente. Las seis pruebas son ejecuciones experimentales documentadas.

**3. Evidencias DB-001 a DB-006**

No encontré identificadores `DB-001` a `DB-006` escritos en los archivos examinados. Para este informe utilizo la siguiente **correspondencia por orden de ejecución**, pendiente de quedar formalizada en el manifiesto.

| ID propuesto | Sujeto | Llamadas | Evidencias y resultados históricos |
|---|---|---:|---|
| DB-001 | Pistolero | 4 | Boceto, corrección bloqueada, primer color y corrección de color. Entrega con pupilas rellenas y márgenes ajustados declarados. |
| DB-002 | Rana romana | 4 | Boceto y dos correcciones; coloreado bloqueado. Solo existe entrega básica. |
| DB-003 | Dálmata | 2 | Boceto y color. Márgenes verticales más estrechos de lo solicitado, según el registro. |
| DB-004 | León rugiendo | 3 | Boceto, corrección de cejas y color. Variación residual de grosor declarada. |
| DB-005 | Porsche 911 | 2 | Boceto y color. Márgenes laterales estrechos y acentos oscuros declarados. |
| DB-006 | Druida celta | 2 | Boceto y color. Discontinuidad en un pliegue y acentos oscuros declarados. |

**Total: 17 llamadas, 15 imágenes producidas y dos bloqueos.** Las observaciones de calidad de esta tabla son resultados históricos registrados, no una nueva validación de aceptación.

Las entregas y sus prompts están en [output/imagegen](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/output/imagegen>), con los nombres completos incluidos en el manifiesto de huellas del apartado 4.

Hay **11 PNG entregados y seis archivos de prompts**. Los `.txt` conservan prompts de generación, correcciones cuando corresponden, prompts de color y observaciones de selección.

Además, localicé estos cuatro candidatos intermedios fuera del repositorio:

| Prueba | Candidato | Archivo |
|---|---|---|
| DB-001 | Primer coloreado, anterior a la corrección final | `exec-ac40aaae-edab-4cda-b914-bec78f459b9b.png` |
| DB-002 | Primer boceto | `exec-91eb9a56-00ab-486a-b06c-2d5386446f39.png` |
| DB-002 | Primera corrección | `exec-a7b38496-ccd9-4d41-87a9-0b3888c1f2c5.png` |
| DB-004 | Boceto anterior a corregir las cejas | `exec-2b365266-a793-48f3-80c8-125b29986519.png` |

Directorio de origen:

```text
C:/Users/cvaldes/.codex/generated_images/01a2309c-794f-7921-b64b-085609be9864/
```

Los 15 PNG de las seis pruebas son **1254 × 1254, RGB**. Pillow no expone metadatos adicionales en `Image.info`. Las 11 entregas locales coinciden byte a byte, por SHA-256, con sus originales del generador.

Los bloqueos están registrados así:

| Prueba | Operación | Error | Request ID |
|---|---|---|---|
| DB-001 | Corrección del boceto | HTTP 400, `moderation_blocked`, etapa `output`, categoría `other` | `5c9ad829-0b44-49ef-9a17-e9d21f0acef9` |
| DB-002 | Coloreado | HTTP 400, `moderation_blocked`, etapa `output`, categoría `other` | `4a627cf4-7183-478d-9737-9a3fd84c0ab2` |

Fuentes verificables:

- [Registro del especialista](<C:/Users/cvaldes/.codex/sessions/2026/12/01/rollout-2026-12-01T08-58-11-01a2309c-794f-7921-b64b-085609be9864.jsonl>): llamadas en líneas `103, 115, 137, 153`; `203, 224, 231, 251`; `303, 323`; `365, 386, 408`; `450, 470`; `516, 536`. Errores en líneas **118 y 254**.
- [Registro del coordinador](<C:/Users/cvaldes/.codex/sessions/2026/12/01/rollout-2026-12-01T08-57-31-01a2309b-df39-7c02-843d-72ec39ccc44b.jsonl>): solicitudes de las seis pruebas desde las líneas `110, 190, 272, 322, 389, 442`.

La taza inicial queda fuera de DB-001 a DB-006. Las ilustraciones históricas de zorro y velociraptor tampoco pertenecen a esta batería.

**4. Huellas SHA-256**

Calculadas sobre los **bytes actuales**, sin normalizar saltos de línea ni codificación.

Configuración —rutas relativas al repositorio—:

```text
2126c564f07f4bcf7006c8746b9d3a826100648345c4e10672c1184936177aed  .codex/config.toml
8f5e8ac510b841bf17aae1934df4423db958c16f655be70db725ee2514f9694c  .codex/agents/dibujante-bocetos.toml
84fb700a611e7c195909e357ec6ad5f481c260a7c3a6f312404416c74db3ba8d  .agents/skills/trazostudio-magenta/SKILL.md
c74f8e8771afe739525be7c56ef789a1ea9fff3c8cdba56f8007f98eadca11f6  .agents/skills/trazostudio-magenta/references/advanced-variant.md
a238fc3e598d373a7208dd05da9354c9dc378d22a4a9c479e85a604bd33cfe92  .agents/skills/trazostudio-magenta/references/basic-variant.md
63c8a9e17fe52bb92b2e0351143efe07c99faba3c7e265c8ac777aefb5fed006  .agents/skills/trazostudio-magenta/references/common-prompt.md
7dadccc30e3892bc89c2a2a12ee4a84e70851250a7d04bee5bda46cf6053a7e6  .agents/skills/trazostudio-magenta/references/validation.md
```

Entregas —todos los nombres siguientes son relativos a `output/imagegen/`—:

```text
21c5093a342ba383245803e8af13a62cea075afdc7c9f948f6ab12d2824b3882  pistolero-disney-basic-20261201-a28fda90.png
56e89a9b7760afdcdad849060dafb5857eb44c18c2ec982e373f088df778a0a2  pistolero-disney-coloreado-20261201-ab875824.png
85df8111a472299dd1fc0022639ef4d25ef03d6ebe2b46f5463d90ac15839a15  pistolero-disney-prompts-20261201-a28fda90.txt

0a1db866dcafa795e67c1262149b44f2f437bddce1596db57a7e39cb55652b6a  rana-romana-disney-basic-20261201-933a0c8a.png
f122d7fcbbf7c23744d9dcc2f4f40f058c2bb80043f61ac9d150c0dddc1d97da  rana-romana-disney-prompts-20261201-933a0c8a.txt

676d4d92e61b0cd88b79a4663c8b968b2187fb39081abf3b9da8b22d31cb9103  dalmata-disney-basic-77ed5456.png
a7d536f7ebeb629af06791d4dd812e43bc16402440bcf8d03378e9c4179842d2  dalmata-disney-coloreado-85c2d3bf.png
9fdc7d4c25a878b2f307284f81c45fc236de1159add1df68650899c8b8050930  dalmata-disney-prompts-77ed5456.txt

f1acfc0c6ace649b96717c02acf80c5babea45441a697ae2e7a9eb0bac9353e4  leon-rugiendo-disney-basic-ad9ef754.png
0276235c12e183c444efc85414fd146653dc8cdecf65632460450b4ebb32632c  leon-rugiendo-disney-coloreado-c79a39a2.png
4296274d74c476a5f1224cff191f2b6cbc3d807481c01731188916694525cd7b  leon-rugiendo-disney-prompts-ad9ef754.txt

13e297a5049249427b048a4a287409bac201ba9daef32bbef692319b89b1c75a  porsche-911-disney-basic-cb4fd137.png
5b9b97749338f6b128b15b127d81a5e34aab75df6a4d143efc9f2491f13411ce  porsche-911-disney-coloreado-b8192029.png
dff7a6f82a008ae9b6be9d06450d14ad5f66ba2a14317b848ad69861d62eb5af  porsche-911-disney-prompts-cb4fd137.txt

78443198f21a86451842ff844e542de29fcfd4c29a28809847116b497b03df4b  druida-celta-disney-basic-d8bd5ce9.png
c43d2a73b9fc433cfe1ec765f4d9c6f92f6d327628adbd0b6f8c7dc9ee52ae5d  druida-celta-disney-coloreado-bca6a975.png
d55486152bd1ec2b366448bf138702ac8f15126d4029617b2a570bcdc33cba86  druida-celta-disney-prompts-d8bd5ce9.txt
```

Candidatos intermedios —relativos al directorio externo de generación indicado anteriormente—:

```text
add3b9c0d864be58ce973778158ef74431d3ecd37db1563bf0c9ad5e4f9ac4ae  exec-ac40aaae-edab-4cda-b914-bec78f459b9b.png
2ef2fa4276af1c53346b08c98434e71c983faad3b309db4f2b437ecd0ca572fc  exec-91eb9a56-00ab-486a-b06c-2d5386446f39.png
4c5d8cc188756e3b369105800291e38f07a46aeccff2a62e4c64c9f742255d64  exec-a7b38496-ccd9-4d41-87a9-0b3888c1f2c5.png
aad4bcf318129f521f8aaff025bd1eeb017aa2321ab4bd427428950b8d8a60dd  exec-2b365266-a793-48f3-80c8-125b29986519.png
```

Skill externo:

```text
706d4d96e1d5c9e6023fe3ccabba1bb34b364024d344fd25b8515ec7d28fe3c4  C:/Users/cvaldes/.codex/skills/.system/imagegen/SKILL.md
```

Fuentes originales de procedencia, **sin propuesta de incluir los registros completos en el paquete distribuible**:

```text
fc44fdbce647a6623b663c70afaf056a1799d442821aa572f96790e44afabd3e  rollout-2026-12-01T08-58-11-01a2309c-794f-7921-b64b-085609be9864.jsonl
efe458f799e3b9ea4eebe66107b01ce8e4b11b285ae4f6095e13e4fe843219c9  rollout-2026-12-01T08-57-31-01a2309b-df39-7c02-843d-72ec39ccc44b.jsonl
```

**5. Implementaciones deterministas reutilizables**

El grafo del proyecto está disponible, pero no devuelve las funciones recientes de `flat_color`. Por ello contrasté esas implementaciones directamente en los archivos actuales.

| Implementación | Capacidad existente | Límite |
|---|---|---|
| [`decode_rgba`, `prepare_image`, `magenta_ink_mask`](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/svg_generator/image.py>) | Decodificación, preparación y selección de tonos magenta | Detectar magenta no certifica que todo sea exactamente `#FF00FF` |
| [`pixel_permissions`](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/svg_generator/flat_color_regions.py:158>) | Distingue tinta, píxeles protegidos y zonas editables | Usa criterios cromáticos y de proximidad; no entiende la anatomía del dibujo |
| `build_regions` en el mismo archivo | Segmentación repetible, identificadores y tratamiento topológico de pequeños huecos | El cierre topológico no acredita que el boceto original tenga contornos cerrados |
| [`propose_colors`](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/svg_generator/flat_color_reference.py:182>) | Alineación, muestreo y propuesta de colores con motivos de revisión | No valida por sí sola la conservación del dibujo generativo |
| [`validate_flat_color`](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/svg_generator/flat_color.py:51>) | Comprueba dimensiones, tipos, rellenos planos, opacidad y cambios en píxeles protegidos o fuera de zonas permitidas | Aplicable al modelo de regiones y composición de ese módulo |
| `render_flat_color` en el mismo archivo | Compone rellenos y genera informes con hashes y contadores de cambios | No fue el mecanismo utilizado por el especialista para generar los coloreados |
| [`color_regions.py`](<C:/0.-REPOSITORIOS-DESARROLLO/0003. EN DESARROLLO/trazoStudio/svg_generator/color_regions.py>) | Separación de capas de color y tratamiento de tinta | Su margen de protección no equivale al margen compositivo del sujeto |

No hay un validador integrado del agente que compruebe conjuntamente RGB exacto, regiones huecas, márgenes mínimos y conservación boceto → coloreado.

Para conservar estas capacidades como **referencia técnica separada**, calculé:

```text
d0d86f7dd87492040803bb425a995b1fbc45f6e8e33aaf2641ad8cb46b1ad0de  requirements.txt
cfd2b1cfa428057dffbc9dd50402355abd2ad2f14bc6bfee7e97d65146763835  svg_generator/image.py
aac26d91884b07675460b2c00aa15e4b1064484977a67091b506f7ede32236d4  svg_generator/color_regions.py
5ed1454da37427ba0f23b95b10213468a2285d54420ddef2c88e03577bd110c1  svg_generator/flat_color.py
2c1d61847ff323ae473679cb1ca985097efe890e474249bb0f302b4b56769afb  svg_generator/flat_color_regions.py
e9b4bfd5a0ced86205a3ef7ace7d1d372a2b425196db780ce10dcd5ac2662054  svg_generator/flat_color_reference.py
132ed096c89edead087859e84e40330e3d471117d0b5562ab74f45c5f49b38e1  tests/test_image.py
cd74785a9e20ccc67281051e6c366e2d9cf4581467cff92120d32cfea5f8e0cd  tests/test_magenta_ink.py
034276372f16305a877510d6dbca5a98d0ab4408c25ad401d1f7174d313553a7  tests/test_magenta_color_layers.py
b149e28a6be91804e9c05987cef58d4d46cfd9b7f03a71d48f40d3206f36c815  tests/test_color_canvas_alignment.py
e5b373294aba4d53a4c7114c08e5b511e888e0c2bbe029ce6bb0be188291e16a  tests/test_flat_color_regions.py
ac5842c750e30f9d689ddbd188c74c111b742b26097ceda76672a554c82c6193  tests/test_flat_color_reference.py
8c9b55d7d24ef98d96fef0cdf76c10aa342ccb3bf0527fd2df82a4dd647e1b6a  tests/test_flat_color_render.py
fefd47a55a3075aad901b96c3cc0f570c2e109ac6a877e7c02a92a06876e4e53  tests/test_flat_color_quality.py
```

Estas huellas corresponden al contenido local, **incluidas las modificaciones pendientes** de los tres módulos `flat_color` y dos tests. No deben atribuirse únicamente a HEAD.

**6. Pruebas automatizadas relacionadas —sin ejecutar—**

Inventario estático de métodos `test_*`; el recuento no representa pruebas superadas:

| Archivo | Métodos | Relación |
|---|---:|---|
| `tests/test_image.py` | 15 | Decodificación, transparencia, límites, orientación, antialiasing |
| `tests/test_magenta_ink.py` | 7 | Selección magenta y separación de rellenos oscuros |
| `tests/test_magenta_color_layers.py` | 2 | Conservación de lienzo y margen de protección de tinta |
| `tests/test_color_canvas_alignment.py` | 2 | Coordenadas y dimensiones de exportación |
| `tests/test_flat_color_regions.py` | 20 | Regiones repetibles, tinta tenue, barreras y píxeles protegidos |
| `tests/test_flat_color_reference.py` | 16 | Propuestas repetibles, alineación y casos que requieren revisión |
| `tests/test_flat_color_render.py` | 11 | Protección, rellenos planos, corrupción y repetibilidad |
| `tests/test_flat_color_quality.py` | 4 | Colores conocidos con ruido, traslación, escala y deformación |
| **Total seleccionado** | **77** | **Ninguno ejecutado en esta preparación** |

Ejemplos particularmente pertinentes:

- `test_faint_and_filled_magenta_are_protected`
- `test_small_gap_is_closed_for_topology`
- `test_composition_preserves_protected_pixels_and_writes_only_allowed`
- `test_validator_rejects_corrupted_protected_pixel`
- `test_outside_allowed_and_nonflat_results_are_rejected`
- `test_repeated_output_hash_and_buffers_match`

También existen pruebas relacionadas en `test_paint_reveal.py`, `test_studio.py` y `test_color_groups.py`. Quedan como referencias complementarias, fuera de la selección de 14 archivos anterior.

Entorno local comprobado mediante consulta de versiones, sin ejecutar tests:

```text
Git:              2.56.1.windows.1
Python proyecto:  3.12.0
Pillow:           13.0.0
NumPy:            2.5.5
SciPy:            1.18.1
scikit-image:     0.26.0
FastAPI:          0.165.0
Uvicorn:          0.54.0
python-multipart: 0.0.34
```

**7. Riesgos y pendientes**

- **La baseline aún no está congelada.** Configuración y evidencias siguen siendo archivos locales modificables.
- **Cuatro candidatos dependen del almacenamiento externo de Codex.** Deben copiarse expresamente cuando se autorice la conservación.
- **HEAD no representa todo el estado técnico observado.** Las implementaciones deterministas contienen cambios locales pendientes.
- **Los IDs DB son una correspondencia propuesta.** Deben registrarse sin renombrar los originales.
- **Los errores y defectos permanecen vigentes.** Congelar no convierte resultados incompletos en PASS.
- **La reproducción generativa exacta no está acreditada.** Se conservan entradas y salidas; no una ejecución determinista del proveedor.
- **Las auditorías previas no se localizaron como informes independientes en los directorios examinados.** Su incorporación requerirá exportar literalmente los mensajes originales y registrar su procedencia.
- **Los registros completos de sesiones contienen contexto ajeno a las pruebas.** No deben incorporarse íntegros al paquete distribuible.
- El examen de los seis `.txt` no encontró los patrones de claves, tokens y claves privadas buscados ni rutas absolutas. Es una comprobación limitada, no una certificación exhaustiva de ausencia de información sensible.
- Los 77 métodos identificados siguen **sin ejecución en esta operación**. No existe aquí aprobación funcional ni del agente ni de las implementaciones reutilizables.

**8. Propuesta exacta de congelación —pendiente del Owner—**

Propongo **un paquete de conservación local, sin commit ni rama**, construido por lista explícita de archivos.

Destino propuesto:

```text
output/baselines/TS-DB-BASELINE-001/
output/baselines/TS-DB-BASELINE-001.zip
output/baselines/TS-DB-BASELINE-001.zip.sha256
```

Contenido previsto:

```text
TS-DB-BASELINE-001/
  agent/
    [los 7 archivos de configuración, conservando sus rutas relativas]

  external-skills/imagegen/
    SKILL.md

  evidence/delivered/
    [los 17 archivos de las seis pruebas, sin renombrarlos]

  evidence/intermediate/
    [los 4 candidatos externos identificados]

  technical-reference/
    [los 14 archivos enumerados y sus rutas relativas]

  records/
    BASELINE-PREPARATION-001.md
    git-state.txt
    environment.json
    cases.json
    calls.jsonl
    provenance.json
    manifest.sha256
```

La selección contiene **43 archivos existentes**: 7 de configuración, 1 skill externo, 17 entregas, 4 candidatos y 14 referencias técnicas. Los archivos de `records/` serían nuevos documentos de conservación, creados únicamente después de la aprobación.

Procedimiento propuesto:

1. Volver a comprobar HEAD, estado Git y las huellas publicadas. Si algún archivo cambia, registrar la diferencia antes de empaquetar.
2. Copiar únicamente los 43 archivos identificados, sin normalizar ni sobrescribir originales y sin búsquedas recursivas amplias.
3. Identificar los 14 archivos técnicos como **referencia local no validada**, separada del agente. Esa selección no se presentará como distribución ejecutable completa de la aplicación.
4. Crear `cases.json` con la correspondencia DB-001…DB-006, candidatos seleccionados/descartados, correcciones, limitaciones y ausencia del color de la rana.
5. Crear `calls.jsonl` con las 17 operaciones: prompt, imagen de entrada por ruta lógica del paquete, resultado o error, identificadores y localizadores de la fuente. Conservar los errores sin reinterpretarlos.
6. Registrar en `provenance.json` los hashes y localizadores de las sesiones originales. Extraer solo los datos pertinentes; excluir mensajes ajenos y bloques internos.
7. Incorporar las auditorías previas mediante exportación literal revisada, sin reconstruirlas de memoria. Sus nombres y hashes deberán añadirse expresamente al manifiesto.
8. Calcular el manifiesto de todos los archivos conservados; verificar las copias frente a los originales.
9. Crear el ZIP, verificar su listado contra la lista permitida y comprobar las huellas de su contenido. Esto verifica conservación, no ejecuta pruebas funcionales.
10. Calcular el SHA-256 del ZIP y conservarlo fuera del propio ZIP. Una segunda copia solo se realizará en un destino de custodia autorizado.

Exclusiones expresas:

```text
.git/
.venv/
.work/
.worktrees/
.pytest_cache/
.playwright-mcp/
cachés, temporales y archivos de bloqueo
configuración global de Codex, auth.json y bases SQLite
registros completos de conversaciones
las dos imágenes de taza
las pruebas históricas de zorro y velociraptor
los dos documentos de flat-color-auto-apply
cualquier archivo no enumerado expresamente
```

No se utilizaría `git add .`, una copia completa del repositorio ni una copia recursiva de `~/.codex`. Los cambios ajenos permanecerían en su ubicación actual.

**Me detengo aquí. La congelación, la ejecución de pruebas y la aprobación del agente quedan pendientes de la decisión del Owner.**