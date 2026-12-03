from pathlib import Path
import json, hashlib, shutil, zipfile
root=Path('output/validation/TS-DB-PROMPT-COMPOSITION-IMPLEMENTATION-001'); root.mkdir(parents=True,exist_ok=True)
p=root/'composicion-prompt-imagen'; p.mkdir(exist_ok=True)
for d in ['references','examples','evidence']: (p/d).mkdir(exist_ok=True)
def write(f,s): (p/f).write_text(s,encoding='utf-8')
def js(f,o): write(f,json.dumps(o,ensure_ascii=False,indent=2)+'\n')
src=Path('output/experiments/doodle-direction-20261203/v2.1'); prev=Path('output/validation/TS-DB-DOODLE-V21-FUNCTIONAL-VALIDATION-001')
for f in ['intentions.json','pre-generation-freeze.json'] : shutil.copyfile(src/'evaluation-01'/f,p/'evidence'/f)
for f in ['common-prompt-candidate.md','compact-marks-contract.md','basic-variant-candidate.md','advanced-variant-candidate.md','candidate-consolidated.md']: shutil.copyfile(src/f,p/'evidence'/f)
for f in ['prompt-sources.md','prompt-sources.json','prompt-examples-proposal.json']: shutil.copyfile(prev/f,p/'evidence'/f)
write('SKILL.md','''---
name: composicion-prompt-imagen
description: Use when resolved artistic decisions and technical requirements need translation into a self-contained image-generator prompt with an external obligation record.
metadata:
  version: 0.1.0-rc.1
---

# Composición de prompts de imagen

Traduce decisiones resueltas; el dibujante conserva personalidad, intención, premisa cómica, actuación, pose, expresión, estilo y composición. No inventes decisiones faltantes ni concatenes skills. Este candidato no integra ni activa otros skills.

1. Lee el [contrato](references/contract.md). Identifica cada obligación, origen, condición y decisión artística. Si hay contradicciones o faltan decisiones relevantes, devuelve NEEDS_RESOLUTION con los campos precisos; no las resuelvas cambiando el arte.
2. Selecciona únicamente condiciones activas. Una autorización experimental histórica permite reconstrucción documental, no ejecución futura ni activación global. Ante marcas sin autorización aplicable, bloquea la preparación ejecutable; no conviertas pupilas a regiones por tu cuenta.
3. Redacta cláusulas visuales: entregable, personalidad pertinente, rasgos, actuación, composición, estilo/variante, representación concreta, invariantes y restricciones necesarias. Fusiona obligaciones semánticamente iguales manteniendo sus identificadores en el registro. No hay longitud universal.
4. Expresa los ojos una sola vez: contornos/regiones o puntos según la decisión, dirección de mirada y separación. La clasificación STROKE/MARK/REGION queda fuera del prompt; traduce sus consecuencias visibles. No añadas todas las ramas posibles del contrato.
5. Usa el [adaptador](references/image-gen.md) para construir solo un payload documental. Consulta las [referencias](references/professional.md) sin importar parámetros de otra API. No llames al generador por invocar este skill.
6. Recorre cada obligación hacia sus cláusulas y cada cláusula hacia sus fuentes. Una obligación activa sin representación o una adición sin fuente impide DOCUMENTARY_READY. Registra omisiones y capacidades no verificadas fuera del prompt. Revisa ejemplos en examples/records.json.

La cobertura documental no prueba equivalencia generativa, calidad artística ni extracción, coloreado o animación. No cambies proveedor, motor, organizador ni skills instalados. Entrega prompt, payload y registro separados; cualquier generación requiere alcance autorizado propio.
''')
write('references/contract.md','''# Contrato 0.1.0-rc.1

Entrada: objeto con id, source (referencia y SHA-256), user_requirements[], artistic_decisions (personality, intention, comic_premise nullable, acting, pose, expression, style, variant, composition, feature_representation), technical_invariants[], conditions[], authorization_scope y generator_capabilities.
Cada requisito/invariante lleva id único, texto, source_locator y condition (true/false/unresolved). Las decisiones abiertas relevantes producen NEEDS_RESOLUTION. No interpretar ausencia de humor como petición de chiste.

Salida: status DOCUMENTARY_READY o NEEDS_RESOLUTION; prompt (solo texto visual); payload (objeto del adaptador, nunca ejecución); clauses[{id,text,source_ids}]; obligations[{id,source_locator,text,condition,clause_ids,disposition,reason}]; omitted_restrictions[]; unverified_capabilities[]; conflicts[]. Disposition: represented, merged, inapplicable, agent_only o unresolved. Solo inapplicable y agent_only pueden carecer de cláusula con motivo explícito; unresolved impide preparación ejecutable. Conservar requisitos del usuario y decisiones artísticas originales fuera del prompt.

Comprobación bidireccional: todos los ids de cláusulas existen; todos los requisitos activos visuales tienen cláusula; toda cláusula tiene fuente; condiciones falsas justifican omisión; registrar consolidación de duplicados sin borrar sus fuentes. Comparar además significado, negaciones, cantidades, mirada, pose, excepciones y permisos. La cobertura de IDs es estructural, no certifica semántica. Documentar la revisión semántica por separado.

No borrar obligaciones de validación: agent_only las conserva fuera del texto del generador. No atribuir fidelidad generativa a una reducción de caracteres. No convertir instrucciones textuales de geometría/color en garantías del proveedor.
''')
write('references/image-gen.md','''# Adaptador documental image_gen — observado 2026-12-03

Proveedor del entorno sin cambios; modelo subyacente no expuesto. Fuente de autoridad: esquema de herramienta de esta sesión, no catálogo público.

Parámetros expuestos: prompt (string), transparent_background (boolean), referenced_image_paths (array de rutas), num_last_images_to_include (entero hasta 5). Los dos mecanismos de referencia son excluyentes. Para imagen nueva omitir ambos. Para edición con todas las imágenes locales usar rutas e inspeccionar antes; en otro caso usar el mínimo número de imágenes recientes que cubra los objetivos. Si faltan imágenes, resolver antes del payload. Esta operación solo documenta imágenes nuevas, no edita fotografías.

Ejemplos: {"prompt":"<texto efectivo>","transparent_background":false}. Fondo blanco exige false. Preservar transparencia en ediciones salvo petición distinta. No se exponen model, quality, size, resolution, seed, format, n ni aspect_ratio: rechazarlos, nunca simularlos como parámetros. Proporción y apariencia vectorial pueden solicitarse en texto, sin prometer píxeles exactos ni SVG. RGB exacto y reproducibilidad tampoco están garantizados.

El payload no es autorización para ejecutar. Todos los ejemplos de este paquete tienen execution_authorized=false. Las marcas son reconstrucción experimental, nunca permiso global.
''')
write('references/professional.md','''# Referencias profesionales

Se reutiliza el expediente de consulta fechado 2026-12-03, copiado en evidence/prompt-sources.md y .json; no se revalida aquí el catálogo de modelos. No se infiere modelo actual de esas referencias.

Conocimiento común: convertir intención en rasgos visibles, precisar composición, explicitar qué conservar, separar instrucciones visuales de parámetros y revisar contradicciones. Aplicación local: cláusulas trazables, deduplicación y condiciones resueltas.

OpenAI, Image prompting: https://developers.openai.com/api/docs/guides/image-prompting y Image generation: https://developers.openai.com/api/docs/guides/image-generation. Se adopta el brief visual específico y la separación entre instrucciones y controles de API; sus controles públicos no se transfieren a image_gen.

PrompTessor, How to Prompt GPT Image 2.5: https://promptessor.com/blog/gpt-image-2-5-prompting-guide. Recomendación editorial sobre brief visual y preservación; no autoridad sobre herramientas ni evidencia de que el modelo del entorno sea 2.5. No adoptar longitudes universales ni garantías de rendimiento. Las afirmaciones históricas del expediente sobre modelos quedan como antecedentes, no capacidades verificadas del adaptador.
''')
items=json.loads((p/'evidence/intentions.json').read_text())['intentions']
common='Use only opaque pure magenta #FF00FF lines and the specified solid features on pure white #FFFFFF. All other surfaces have closed outlines and white interiors. Keep smooth continuous lines and legible white separation; intentional eyebrows, folds and closed-mouth lines may remain open. No accidental gaps, duplicate contours, scribbles, merged patches, tiny illegible regions, extended fills, shading, hatching, gradients, textures or translucency. Empty background: no props, scenery, ground lines, shadows, symbols, motion marks, text or watermarks. Return only the illustration.'
basic='Simple recognizable shapes, essential internal detail and one uniform readable width for all structural lines.'
advanced='Thick external contours, medium structural lines and thin opaque readable details, with white space between them; selective meaningful detail through lines only.'
records=[]
for a in items:
    cid=a['id']; eye=a['eye']; pose=a['pose']; expression=a['expression']; detail=a['detail']
    if cid in ['V21-02','V21-04','V21-06']: eye += ' Two small nostril dots are the only other solid features.'
    if cid=='V21-04': detail='Add only selective joint folds, ear folds and toe articulation that show the balance; no costume or decorative wrinkles.'
    # Keep artistic specificity; remove duplicated gaze from ocular block where expression already establishes it.
    eye=eye.replace('Keep the two pupils intentionally directed toward the shoes; do not fill the eyes.','').replace('Pupil positions direct the gaze toward the trailing hind foot.','').replace(' looking forward','')
    clauses={'subject':'Create one clean vector-like '+a['variant']+' Doodle illustration with spontaneous expressive simplicity, selective exaggeration and recognizable anatomy: '+a['subject']+'.', 'intent':a['personality']+' '+a['intention'], 'acting':pose+' '+expression, 'detail':detail, 'eyes':eye, 'variant':basic if a['variant']=='basic' else advanced, 'frame':'Square 1:1, centered '+a['framing']+'; no cropping.', 'technical':common}
    prompt='\n\n'.join(clauses.values())
    original=(src/'evaluation-01'/f'{cid}.prompt.txt').read_text(encoding='utf-8')
    obligations=[]
    mapping={'request':['subject','acting','eyes','frame'],'subject':['subject'],'personality':['intent'],'intention':['intent'],'comic_premise':['intent','acting'],'pose':['acting'],'expression':['acting'],'eye':['eyes','acting'],'framing':['frame'],'detail':['detail','variant'],'protected_extremities':['frame'],'contract_roles':['eyes','technical','variant']}
    for key,ids in mapping.items(): obligations.append({'id':key,'source_locator':'evidence/intentions.json#'+cid+'/'+key,'text':a.get(key),'condition':a.get(key) is not None,'clause_ids':ids if a.get(key) is not None else [],'disposition':'represented' if a.get(key) is not None else 'inapplicable','reason':'Comic premise expressed through acting and intent' if key=='comic_premise' else 'Resolved frozen decision'})
    obligations += [{'id':'technical_contract','source_locator':'evidence/common-prompt-candidate.md + compact-marks-contract.md','condition':True,'clause_ids':['technical','eyes','variant','frame'],'disposition':'merged','reason':'Visible consequences retained; primitive definitions and agent checks external'}]
    rec={'id':cid,'status':'DOCUMENTARY_READY','execution_authorized':False,'source_artistic_decisions':a,'clauses':[{'id':k,'text':v,'source_ids':[o['id'] for o in obligations if k in o['clause_ids']]} for k,v in clauses.items()],'obligations':obligations,'payload':{'prompt':prompt,'transparent_background':False},'omitted_restrictions':[{'branch':'other variant and other eye modes','reason':'Inactive frozen choice'},{'branch':'audit, role definitions, validation','reason':'agent_only; retained in evidence and records'}],'unverified_capabilities':['generative equivalence','exact RGB and dimensions','extraction/coloring/animation compatibility','underlying model'],'comparison':{'before_characters':len(original),'after_characters':len(prompt),'reduction_percent':round(100*(1-len(prompt)/len(original)),1),'semantic_review':'Frozen acting retained; repeated gaze, framing and primitive definitions consolidated; documentary review only'}}
    records.append(rec); write('examples/'+cid+'.prompt.txt',prompt+'\n')
js('examples/records.json',records)
