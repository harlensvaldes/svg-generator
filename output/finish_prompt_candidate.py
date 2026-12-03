exec(open('output/build_prompt_candidate.py',encoding='utf-8-sig').read())
sea=json.loads((p/'evidence/prompt-examples-proposal.json').read_text())['examples'][-1]
clauses={'character':'Create one professional humorous advanced Doodle seahorse inspired by expressive classical cartoon animation: mischievous, self-satisfied and charming, a sophisticated overconfident comedian convinced of his importance. Long recognizable snout, proud lifted chest, prominent round belly, half-closed eyes, cheeky asymmetric open smile and asymmetrically raised eyebrows.', 'acting':'One anthropomorphic fin rests at the waist; the other gestures elegantly and theatrically. Coherent recognizable seahorse anatomy, expressive S-shaped body silhouette (no construction line), spiral tail. Full body in three-quarter view, centered on square 1:1 canvas with generous margins around snout, fins and tail.', 'eyes':'Distinct outer eye contours and eyelids enclose white sclera; separate compact solid pupils are the only filled features. If an iris is represented, outline it separately with a white interior; do not introduce unnecessary iris rings. Outline mouth cavity, tongue and any visible teeth separately with white interiors.', 'detail':'Selected dorsal spines, fin structures and curved body segments. '+advanced,'technical':common}
prompt='\n\n'.join(clauses.values()); write('examples/seahorse.prompt.txt',prompt+'\n')
records.append({'id':'seahorse','status':'DOCUMENTARY_READY','execution_authorized':False,'provenance':sea['provenance'],'source':'evidence/prompt-examples-proposal.json#seahorse-user-reconstruction-proposal','source_artistic_decisions':sea,'clauses':[{'id':k,'text':v,'source_ids':['seahorse-source']} for k,v in clauses.items()],'obligations':[{'id':'seahorse-source','condition':True,'clause_ids':list(clauses),'disposition':'merged','reason':'Character, acting, anatomy, eye representation, advanced line hierarchy and technical contract retained; no primitive taxonomy in prompt'}],'payload':{'prompt':prompt,'transparent_background':False},'omitted_restrictions':[{'branch':'basic, dot eyes, costume and hair surfaces','reason':'inapplicable to this reconstruction'},{'branch':'audit and role definitions','reason':'agent_only'}],'unverified_capabilities':['original prompt provenance','generative equivalence','extraction/coloring/animation','exact RGB and dimensions'],'comparison':{'before_characters':len(sea['prompt']),'after_characters':len(prompt),'reduction_percent':round(100*(1-len(prompt)/len(sea['prompt'])),1)}})
js('examples/records.json',records)
write('references/conservation-review.md','''# Revisión documental

Los seis registros conservan las decisiones originales completas y referencias por campo. El caballito conserva la reconstrucción completa y su procedencia; no es evidencia del prompt original.

V21-01: reverencia digna, zapatos cruzados, contrainclinación, vergüenza y mirada hacia zapatos conservados. Pupilas sólidas separadas de esclerótica blanca, sin iris.
V21-02/04: solemnidad, cuatro miembros, balance de ballet y barriga contrapesando conservados. Dos ojos punto y dos fosas son las únicas marcas; avanzada añade pliegues/articulación y jerarquía, sin cambiar actuación. Se elimina referencia dependiente a V21-02 del prompt 04.
V21-03: avance hacia izquierda y cabeza hacia pata rezagada; esclerótica, iris y pupilas permanecen regiones blancas separadas. No se aplica permiso de puntos.
V21-05: postura frontal recta, brazos bajos, seriedad sin sonrisa; no se fuerza humor ni dinamismo.
V21-06: quietud sentada, mano bajo mentón y curiosidad; no se introduce premisa cómica.
Caballito: sobreconfianza sofisticada, hocico largo, barriga, pecho, sonrisa abierta asimétrica, aletas teatrales, cola espiral y acción S conservados; boca/lengua blancas y pupilas compactas distintas del ojo. Iris condicional conservado porque la reconstrucción no resuelve su presencia: no se inventa una decisión.

Redundancias: las definiciones de primitivas se retiran del texto visual; la consecuencia ocular aparece en eyes, tinta y cierres generales en technical, grosor en variant. La mirada se conserva en actuación cuando duplicaba eyes. Los interiores blancos generales aplican también a pelo/ropa/calzado representados, sin enumerar superficies ausentes. El permiso de características sólidas se limita a las enumeradas; nunca alcanza superficies extensas. Se conservan contornos cerrados, separación, opacidad, líneas abiertas intencionales y prohibiciones de fondos/rellenos.

Fuera del prompt quedan roles, fuentes, autorización y controles funcionales. Reducir caracteres no prueba interpretación equivalente. Revisión realizada por el implementador, sin evaluación independiente ni generación. Los ejemplos con marcas son reconstrucciones documentales del experimento autorizado históricamente; no habilitan ejecución actual.
''')
checks=[]
for r in records:
    ids={c['id'] for c in r['clauses']}
    assert all(set(o['clause_ids'])<=ids for o in r['obligations'])
    assert all(o['clause_ids'] for o in r['obligations'] if o['condition'])
    assert all(c['source_ids'] for c in r['clauses'])
    assert set(r['payload'])=={'prompt','transparent_background'}
    assert r['comparison']['after_characters']<r['comparison']['before_characters']
    assert not r['execution_authorized']
    checks.append({'id':r['id'],'structural_coverage':'PASS','payload_allowlist':'PASS','comparison':r['comparison']})
js('evidence/check-results.json',{'checks':checks,'semantic_review':'references/conservation-review.md','generative_equivalence':'NOT_VERIFIED','images_generated':0})
write('REPORT.md','''# TS-DB-PROMPT-COMPOSITION-IMPLEMENTATION-001

Candidato independiente 0.1.0-rc.1, sin instalación ni integración. Siete prompts condensados y autosuficientes: seis fichas congeladas V2.1 y reconstrucción del caballito. Contrato, adaptador, referencias, registros y revisión documental incluidos.

Comprobación estructural realizada: enlaces de obligaciones a cláusulas, fuentes de cláusulas, lista de parámetros y reducción por caso. Resultados en evidence/check-results.json. Revisión semántica del implementador en references/conservation-review.md; no equivale a evaluación independiente ni generativa. No hay certificación de fidelidad artística, extracción, coloreado o animación. Referencias profesionales reutilizadas del expediente anterior, sin renovar afirmaciones sobre modelos.

Marcas compactas permanecen experimentales. Ningún ejemplo autoriza ejecución. No se generaron imágenes ni se modificaron skills instalados, motor u organizador. Sin commits ni push. Pendiente evaluación del arquitecto y Owner.

Distribución: extraer el ZIP en una carpeta de revisión; SKILL.md y rutas relativas no dependen del checkout. No copiar a directorios de skills activos durante esta evaluación. SHA256SUMS.json cubre todos los archivos del paquete excepto el propio manifiesto; el hash del ZIP se entrega aparte.
''')
manifest={str(f.relative_to(p)).replace('\\','/'):hashlib.sha256(f.read_bytes()).hexdigest() for f in p.rglob('*') if f.is_file() and f.name!='SHA256SUMS.json'}; js('SHA256SUMS.json',manifest)
z=root/'composicion-prompt-imagen-0.1.0-rc.1.zip'
with zipfile.ZipFile(z,'w',zipfile.ZIP_DEFLATED) as out:
 for f in p.rglob('*'):
  if f.is_file(): out.write(f,str(f.relative_to(root)))
with zipfile.ZipFile(z) as zin:
 for name,h in manifest.items(): assert hashlib.sha256(zin.read('composicion-prompt-imagen/'+name)).hexdigest()==h
(root/'SHA256SUMS.txt').write_text(hashlib.sha256(z.read_bytes()).hexdigest()+'  '+z.name+'\n',encoding='utf-8')
print(json.dumps(checks,indent=2)); print('ZIP manifest verified:',len(manifest),'files')
