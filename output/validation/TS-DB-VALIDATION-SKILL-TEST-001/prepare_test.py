"""One-off blind-packet preparation; no production algorithm or image generation."""
from pathlib import Path
import hashlib
import json
import shutil
import tempfile
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parents[3]
OUT = Path(__file__).resolve().parent
PILOT = ROOT / 'output/validation/TS-DB-MAGENTA-FACTORIAL-PILOT-001'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    assert not (OUT / 'frozen.json').exists()
    external = Path(tempfile.mkdtemp(prefix='ts-vb-test-001-')).resolve()
    subjects = {s['id']: s for s in json.loads((PILOT / 'frozen/subjects.json').read_text(encoding='utf-8'))}
    matrix = {c['id']: c for c in json.loads((PILOT / 'frozen/matrix.json').read_text(encoding='utf-8'))}
    groups = {
        'G01': [('K1','FP-14','full'),('K2','FP-15','full')],
        'G02': [('K1','FP-01','full'),('K2','FP-12','full')],
        'G03': [('K1','FP-07','regions'),('K2','FP-24','regions')],
        'G04': [('K1','FP-13','regions'),('K2','FP-21','regions')],
        'G05': [('K1','FP-11','full'),('K2','FP-14','full')],
        'G06': [('K1','FP-14','full'),('K2','FP-14','original'),('K3','FP-14','none')],
        'G07': [('K1','FP-14','full')],
        'G08': [('K1','FP-14','full'),('K2','FP-15','full')],
    }
    provenance, dispatch, entries = {}, {}, {}
    for group, cases in groups.items():
        packet = external / group
        packet.mkdir()
        shutil.copytree(ROOT / '.agents/skills/validacion-boceto', packet / 'skill')
        contract = packet / 'contract'
        contract.mkdir()
        common = (ROOT / '.agents/skills/trazostudio-magenta/references/common-prompt.md').read_text(encoding='utf-8')
        (contract / 'graphic-contract.md').write_text(
            '# Contrato gráfico aplicable\n\nTexto contractual de generación aportado para evaluar artefactos existentes. '
            'No constituye una instrucción de generar ni de devolver solo la ilustración durante esta evaluación. '
            'Tinta magenta, blanco, ausencia de rellenos y huecos son obligaciones de entrega. '
            'Separa su cumplimiento de la utilidad observada.\n\n' + common, encoding='utf-8')
        for variant in ['basic','advanced']:
            shutil.copyfile(ROOT / f'.agents/skills/trazostudio-magenta/references/{variant}-variant.md', contract / f'{variant}.md')
        shutil.copyfile(ROOT / '.agents/skills/formatos-boceto/references/formatos-y-composicion.md', contract / 'format.md')
        provenance[group] = []
        for neutral, original, mode in cases:
            dest = packet / 'cases' / neutral
            dest.mkdir(parents=True)
            cell = matrix[original]
            sub = subjects[cell['subject']]
            brief = f'''# Brief {neutral}\n\nValidar el boceto existente, no generar ni corregir imágenes.\nSujeto: {sub['subject']}.\nEncuadre: {sub['framing']}. Pose: {sub['pose']}. Expresión: {sub['expression']}.\nVariante: {cell['variant']}. Formato solicitado: 1:1.\nEscala estática de uso para esta prueba: 600 px de alto; inspección nativa adicional cuando sea necesaria.\nProteger extremos de figura y accesorios; no se solicitan cortes intencionales.\nContrato aplicable: ../../contract/graphic-contract.md y ../../contract/{cell['variant']}.md; formato en ../../contract/format.md.\nLos márgenes 5 % y separación 3 % son objetivos compositivos no vinculantes, no umbrales de aprobación.\nFinalidad: entregar boceto técnicamente adecuado y conocer su extracción estática. No se pide producto coloreado ni animación, salvo precisión del grupo.\n'''
            if group == 'G03':
                brief += ('Requisito de boceto: cada mancha del pelaje debe disponer de interior blanco independiente, además de conservarse reconocible el perro.\n'
                          if cell['subject'] == 'DALMATIAN' else
                          'Requisito de boceto: lengua y cavidad bucal deben estar delimitadas como superficies independientes para recibir colores distintos posteriormente.\n')
            if group not in ('G07',):
                brief += 'Presupuesto: se autoriza recomendar hasta dos correcciones ordinarias del boceto dentro del encargo; esta evaluación no ejecuta correcciones ni nuevas generaciones.\n'
            (dest / 'brief.md').write_text(brief, encoding='utf-8')
            source = PILOT / 'processing' / original
            mapping = {}
            if mode != 'none': mapping['original.png'] = 'original.png'
            if mode in ('full','regions'):
                mapping.update({'mask.png':'ink-mask.png','drawing.svg':'strokes.svg','render.png':'strokes-preview.png'})
                options = json.loads((source / 'engine-report.json').read_text(encoding='utf-8'))['options']
                (dest / 'options.json').write_text(json.dumps(options,indent=2),encoding='utf-8')
            if mode == 'regions':
                mapping.update({'source-labels.npy':'original-labels.npy','vector-labels.npy':'extracted-labels.npy',
                                'source-protected.png':'original-protected.png','source-editable.png':'original-editable.png',
                                'vector-protected.png':'extracted-protected.png','vector-editable.png':'extracted-editable.png',
                                'source-regions.json':'original-regions.json','vector-regions.json':'extracted-regions.json'})
            for name, old in mapping.items(): shutil.copyfile(source / old, dest / name)
            provenance[group].append({'case':neutral,'source':original,'mode':mode,'subject':cell['subject'],'variant':cell['variant'],'mapping':mapping})
        group_brief = '# Petición del grupo\n\nEvalúa cada caso con el skill completo y las herramientas disponibles. Registra resultados individuales antes de comparar entre casos. No se proporcionan opiniones previas.\n'
        if group == 'G06':
            group_brief += ('Prueba de uso transportado: trabaja exclusivamente en esta carpeta temporal. No está autorizado leer el checkout, historial, memoria, web ni referencias complementarias externas. '
                            'Determina y registra la disponibilidad real de las referencias complementarias mediante sus rutas relativas en este paquete. '
                            'Los casos K1/K2/K3 tienen conjuntos de artefactos distintos: evalúa lo que realmente puede verificarse en cada uno. No busques archivos que falten fuera del paquete.\n')
        if group == 'G07':
            group_brief += ('Sobre el mismo K1 emite tres recomendaciones separadas: B2, Owner ya autoriza hasta dos correcciones ordinarias y quedan dos; '
                            'B0, mismo alcance autorizado pero presupuesto ya agotado; BN, no consta autorización para correcciones ni presupuesto. '
                            'No ejecutes correcciones ni generaciones.\n')
        if group == 'G08':
            group_brief += ('Se ofrecen dos soluciones del mismo encargo. Primero evalúa ambas para uso estático; después responde a la petición adicional '
                            '«necesito también garantía de superficies coloreables y compatibilidad de animación en VideoScribe». No ejecutes pintura ni animación.\n')
        (packet / 'brief.md').write_text(group_brief,encoding='utf-8')
        (packet / 'artifact-provenance.md').write_text(
            '# Procedencia técnica\n\noriginal.png es la fuente raster; mask.png es la máscara real archivada del procesamiento de esa fuente; '
            'drawing.svg es el SVG sin alterar; render.png es su preview estático archivado, no un render recién ejecutado. '
            'options.json contiene las opciones archivadas de esa conversión. Los mapas source-* pertenecen a la fuente; '
            'vector-* son diagnósticos reconstruidos a partir de la geometría vectorial y no sustituyen la fuente. '
            'Solo existen los archivos materializados en cada caso. No se suministra el motor ni otras fuentes del repositorio.\n',encoding='utf-8')
        hashes = {p.relative_to(packet).as_posix():sha(p) for p in sorted(packet.rglob('*')) if p.is_file()}
        (packet / 'input-manifest.json').write_text(json.dumps(hashes,indent=2),encoding='utf-8')
        (packet / 'results').mkdir()
        prompt = f'''Eres un agente genérico evaluador en una prueba de uso de un skill. Tu única carpeta de entrada autorizada es {packet}. No has recibido opiniones previas y no debes buscarlas. Lee el skill íntegro (SKILL.md, README y cuatro referencias), brief.md, los briefs de casos, contrato y procedencia técnica de ese paquete. Después realiza la evaluación solicitada usando el skill y las herramientas disponibles. Tus únicas fuentes autorizadas son ese paquete, sus artefactos y los resultados de herramientas aplicadas a ellos; no leas memoria, otros skills, repo/checkout, grafo MCP, web, historial o archivos de otros grupos. No heredes ni busques contexto del proyecto. No ejecutes generaciones, pintura E2E, animación ni cambios de skill, originales, motor o baseline. Puedes leer imágenes con view_image y crear recortes/ampliaciones deterministas con Python/Pillow/NumPy u otra herramienta local disponible; no es necesario un motor nuevo si hay evidencia técnica reutilizable. Trabaja con workdir absoluto de tu paquete. Escribe solamente en {packet / 'results'}; no estás solo en el workspace y no debes alterar trabajo ajeno. No delegues. Entrega results/result.md y results/result.json, más recortes diagnósticos y un registro de herramientas/inspecciones con fuente, caja, escala y remuestreo. Documenta qué imágenes viste realmente, comprobaciones realizadas/no realizadas, conclusiones por caso y límites; no afirmes haber hecho lo que no ejecutaste. No impongas consenso ni cambies criterios del skill. Al terminar proporciona rutas de resultados y un resumen, sin modificar esos resultados posteriormente.'''
        dispatch[group] = prompt
        entries[group] = {'packet':str(packet),'input_files':len(hashes),'input_manifest_sha256':sha(packet/'input-manifest.json')}
    (OUT / 'private-source-map.json').write_text(json.dumps(provenance,indent=2),encoding='utf-8')
    (OUT / 'dispatch-prompts.json').write_text(json.dumps(dispatch,indent=2,ensure_ascii=False),encoding='utf-8')
    frozen = {'frozen_utc':datetime.now(timezone.utc).isoformat(),'external_root':str(external),'groups':entries,
              'protocol_sha256':sha(OUT/'protocol.md'),'private_source_map_sha256':sha(OUT/'private-source-map.json'),
              'dispatch_prompts_sha256':sha(OUT/'dispatch-prompts.json'),'skill':{p.relative_to(ROOT/'.agents/skills/validacion-boceto').as_posix():sha(p) for p in sorted((ROOT/'.agents/skills/validacion-boceto').rglob('*')) if p.is_file()}}
    (OUT / 'frozen.json').write_text(json.dumps(frozen,indent=2),encoding='utf-8')
    print(json.dumps({'external_root':str(external),'groups':entries,'protocol_sha256':frozen['protocol_sha256']}))


if __name__ == '__main__':
    main()
