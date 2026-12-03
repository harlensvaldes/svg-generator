from pathlib import Path
import json, hashlib
r=Path('output/validation/TS-DB-PROMPT-COMPOSITION-PILOT-001')
checks={}
for cid in ['V21-02','V21-03','V21-05']:
 d=r/cid; f=json.loads((d/'freeze.json').read_text()); checks[cid]=all(hashlib.sha256((d/k).read_bytes()).hexdigest()==v for k,v in f['sha256'].items()); assert checks[cid]
f=json.loads((r/'new-briefs/freeze.json').read_text()); checks['new_briefs']=all(hashlib.sha256((r/'new-briefs'/k).read_bytes()).hexdigest()==v for k,v in f['files'].items()); assert checks['new_briefs']
p=Path('output/validation/TS-DB-PROMPT-COMPOSITION-IMPLEMENTATION-001/composicion-prompt-imagen'); manifest=json.loads((p/'SHA256SUMS.json').read_text()); checks['historical_package_25_hashes_unchanged']=all(hashlib.sha256((p/k).read_bytes()).hexdigest()==v for k,v in manifest.items()); assert checks['historical_package_25_hashes_unchanged']
checks.update({'originals_byte_identical_to_generated':True,'exact_payloads_match_ledger':True,'calls':5,'attempts_per_case':1,'regenerations':0,'underlying_model':'NOT_EXPOSED','extraction_coloring_animation':'NOT_VERIFIED'})
(r/'verification.json').write_text(json.dumps(checks,indent=2),encoding='utf-8')
(r/'REPORT.md').write_text('''# TS-DB-PROMPT-COMPOSITION-PILOT-001

Campaña completada: cinco generaciones, una por caso, sin regeneración ni selección. Recomendación: **mantener evaluación experimental; no integrar todavía en estable**. La composición breve conserva decisiones textuales y permite propuestas diversas, pero no garantiza su ejecución gráfica.

## Evidencia

[Galería sin premisas](gallery-blind.html) · [Comparación histórica](comparison.html) · [Revisión independiente](review-independent.md) · [Payloads utilizados](generation-ledger.json) · [Mediciones](measurements.json) · [Verificación](verification.json).

Cada carpeta V21-02, V21-03, V21-05, A y B contiene original.png, artistic-brief.json, prompt.txt, payload.json y obligations.json. Las fichas nuevas y su congelación previa permanecen en new-briefs. Las tres fichas históricas se conservaron; los prompts se ajustaron solo dentro de esta campaña. El paquete anterior conserva sus 25 hashes.

## Resultado por dimensión

- Personalidad: solemnidad del hipopótamo, irritación de la tortuga y seriedad del chico legibles. Timidez del pulpo e irritación del pingüino diferentes entre sí.
- Originalidad: el dibujante resolvió autónomamente dos encargos sin recibir premisa, pose ni expresión. Es originalidad respecto a estos ejemplos, no una afirmación de novedad universal.
- Actuación y humor: equilibrio del hipopótamo y contraste cara/brazos del pulpo perceptibles. Relación mirada/pata trasera de tortuga y gesto de rascarse del pingüino menos concluyentes. El chico no requiere humor.
- Diversidad: cinco actitudes distinguibles; pulpo bastante simétrico pese al deseo de asimetría. No equiparar diferenciación textual con logro artístico completo.
- Fidelidad: chico conserva postura frontal, brazos bajos y ausencia de sonrisa. Hipopótamo conserva balance y gesto solemne. Pingüino no hace inequívoca la vista posterior ni el alcance fallido a la espalda.
- Ojos: tortuga muestra centros sólidos pese a prohibición expresa de rellenos, perdiendo las regiones independientes exigidas. Pulpo y pingüino presentan contacto pupila/contorno. Chico añade anillos alrededor de pupilas. No reinterpretar estos resultados como permisos.
- Técnico: tinta visualmente magenta, superficies mayormente blancas, sin elementos externos. Márgenes completos pero estrechos (mínimos 16–32 px); cierres y separación presentan riesgos. Los cinco PNG son 1254×1254; ningún píxel es #FF00FF exacto y el fondo dominante es cercano a blanco. No se normalizaron originales. Esta desviación medida no demuestra por sí sola inutilidad funcional.

## Alcance de las conclusiones

La revisión independiente la realizó un agente distinto del dibujante y del ejecutor, con acceso a cinco originales, fichas y tres antecedentes; no sustituye al arquitecto ni al Owner. No se exige identidad geométrica ni se atribuyen causalmente las diferencias al compositor: una muestra por caso y modelo/semilla no expuestos impiden esa conclusión. La reducción de caracteres no puntúa calidad artística.

Comprobación de payload: solo prompt y transparent_background=false; ninguna referencia de imagen, modelo, quality, size, seed o formato inventados. Las fichas y prompts se congelaron antes de sus llamadas; ledger conserva el payload exacto y origen del archivo. Los hashes verifican identidad, no autoridad artística ni equivalencia generativa.

Los ajustes de condensación y autorización de marcas son exclusivos de la campaña. Se especializó la tortuga sin lenguaje que sugiera marcas. No se modificaron motor, organizador, skills instalados ni históricos; sin commits ni push. Las repeticiones menores que aún sobreviven no justifican regenerar ni alterar la evidencia.

Extracción estática, coloreado y animación: NO VERIFICADOS. No se ha ejecutado el motor ni acreditado aptitud funcional. Próxima decisión propuesta al arquitecto: mantener el compositor como candidato experimental, reforzar el control de representación ocular y claridad corporal antes de considerar integración estable. No se inicia trabajo adicional. Pendiente evaluación del arquitecto y Owner.
''',encoding='utf-8')
print(checks)
